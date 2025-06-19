import json
import re
from abc import ABC, abstractmethod
from datetime import timezone, datetime, timedelta
from json import JSONDecodeError
from typing import Any, Dict, Iterator, Optional, Callable, Iterable, Literal

from explib4.expression import Expression
from explib4.simpleORM import SimpleDocument
from explib4.time_parser import ESDateMathParser

OPERATORS = ["eq", "neq", "lt", "lte", "gt", "gte", "range", "wildcard", "re", "prefix"]
AdapterType = Literal["es", "python"]


# 适配器抽象基类
class Adapter(ABC):
    @abstractmethod
    def transform(self, expr: Expression, **variables: Any) -> Any:
        pass

    @abstractmethod
    def matched(self, expr: Expression, data: Any, **variables: Any) -> bool:
        pass

    @abstractmethod
    def matched_each(self, exprs: list[Expression], data: Any, **variables: Any) -> Dict[str, bool]:
        pass

    @abstractmethod
    def filter(self, expr: Expression, dataset: Any, **variables: Any) -> Iterator[Any]:
        pass

    def _resolve_value(self, value: Any, expr: Optional[Expression] = None, **variables: Any) -> Any:
        if isinstance(value, list):
            return [self._resolve_value(v, expr, **variables) for v in value]
        if isinstance(value, str) and value.startswith("{{") and value.endswith("}}"):
            var_name = value[2:-2]
            if var_name not in variables:
                raise ValueError(f"Variable {var_name} not provided")
            return variables[var_name]
        elif isinstance(value, str):
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            if value.startswith("[") and value.endswith("]") and expr.operator != "range":
                try:
                    parsed = json.loads(value)
                    if isinstance(parsed, list) and len(parsed) == 1:
                        return parsed[0]
                    return parsed
                except JSONDecodeError:
                    pass
            if value.startswith("now") or re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", value):
                try:
                    parser = ESDateMathParser()
                    tz = self._get_timezone(expr, **variables)
                    return parser.parse(value, timezone=tz)
                except ValueError:
                    return value
            return value
        return value

    def _get_timezone(self, expr: Optional[Expression] = None, **variables: Any) -> Optional[timezone]:
        tz_str = None
        if expr is not None and expr.extras:
            tz_str = expr.extras.get("time_zone")
        if tz_str is None:
            tz_str = variables.get("time_zone")
        if tz_str is None:
            return None
        try:
            hours = int(tz_str.replace(":", "")[:3])
            return timezone(timedelta(hours=hours))
        except ValueError:
            return None

    def _normalize_value(self, value: Any) -> Any:
        if isinstance(value, (list, tuple, set)):
            return [self._normalize_value(v) for v in value]
        if isinstance(value, str):
            try:
                dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt
            except ValueError:
                pass
            if value.isdigit():
                return int(value)
            try:
                return float(value)
            except ValueError:
                return value
        return value

    def _get_nested_value(self, data: Any, key: str) -> Any:
        if not key:
            return data
        keys = key.split(".")
        current = data
        for k in keys:
            if isinstance(current, dict):
                current = current.get(k)
            elif isinstance(current, SimpleDocument):
                current = getattr(current, k, None)
            else:
                return None
            if current is None:
                break
        return current


class PythonAdapter(Adapter):
    """
    用途: 针对 Python 环境将表达式转换为可执行的 Callable。
    """

    def transform(self, expr: Expression, **variables: Any) -> Callable[[Dict[str, Any]], bool]:
        """
        用途: 将单一表达式转换为返回布尔值的 Python 函数。
        """
        value = self._resolve_value(expr.value, expr, **variables)
        value = self._normalize_value(value)
        # 仅当在额外参数中明确提供时，才使用不区分大小写的方式。
        case_insensitive = expr.extras.get(
            "case_insensitive") if expr.extras and "case_insensitive" in expr.extras else None

        def make_comparator(op: str, val: Any) -> Callable[[Dict[str, Any]], bool]:
            if isinstance(val, datetime):
                def dt_comparator(data: Dict[str, Any]) -> bool:
                    x = self._get_nested_value(data, expr.key)
                    x_dt = self._normalize_value(x)
                    if not isinstance(x_dt, datetime):
                        return False
                    if x_dt.tzinfo is None:
                        x_dt = x_dt.replace(tzinfo=timezone.utc)
                    if val.tzinfo is None:
                        val_tz = val.replace(tzinfo=timezone.utc)
                    else:
                        val_tz = val
                    if op == "eq":
                        return x_dt == val_tz
                    elif op == "neq":
                        return x_dt != val_tz
                    elif op == "gt":
                        return x_dt > val_tz
                    elif op == "gte":
                        return x_dt >= val_tz
                    elif op == "lt":
                        return x_dt < val_tz
                    elif op == "lte":
                        return x_dt <= val_tz
                    return False

                return dt_comparator
            elif op == "eq":
                # 执行转换的时候，value入参需要时列表
                if isinstance(val, list):
                    if case_insensitive:
                        return lambda data: any(
                            str(self._get_nested_value(data, expr.key)).lower() == str(v).lower()
                            for v in val
                        )
                    return lambda data: self._get_nested_value(data, expr.key) in val
                if case_insensitive and isinstance(val, str):  # 修正为检查 str
                    return lambda data: str(self._get_nested_value(data, expr.key)).lower() == str(val).lower()
                return lambda data: self._get_nested_value(data, expr.key) == val

            elif op == "neq":
                if isinstance(val, list):
                    if case_insensitive:
                        return lambda data: all(
                            str(self._get_nested_value(data, expr.key)).lower() != str(v).lower()
                            for v in val
                        )
                    return lambda data: self._get_nested_value(data, expr.key) not in val
                if case_insensitive and isinstance(val, str):  # 修正为检查 str
                    return lambda data: str(self._get_nested_value(data, expr.key)).lower() != str(val).lower()
                return lambda data: self._get_nested_value(data, expr.key) != val
            elif op == "range":
                if not isinstance(val, str):
                    raise ValueError(f"range value must be str: {val}")
                match = re.match(r"^([\[\(])(.*),(.*)([\]\)])$", val)
                if not match:
                    raise ValueError(f"Invalid range format: {val}")
                left_bracket, start, end, right_bracket = match.groups()
                parser = ESDateMathParser()
                tz = self._get_timezone(expr, **variables)
                start_val = start.strip()
                end_val = end.strip()
                if start_val.startswith("now") or re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", start_val):
                    start = parser.parse(start_val, timezone=tz)
                else:
                    start = self._normalize_value(start_val)
                if end_val.startswith("now") or re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", end_val):
                    end = parser.parse(end_val, timezone=tz)
                else:
                    end = self._normalize_value(end_val)

                def range_comparator(data: Dict[str, Any]) -> bool:
                    x = self._get_nested_value(data, expr.key)
                    x = self._normalize_value(x)
                    if not isinstance(x, (int, float, datetime)):
                        return False
                    left_ok = x >= start if left_bracket == "[" else x > start
                    right_ok = x <= end if right_bracket == "]" else x < end
                    return left_ok and right_ok

                return range_comparator
            elif op == "wildcard":
                pattern = re.escape(str(val)).replace(r'\*', '.*').replace(r'\?', '.')
                pattern = f"^{pattern}$"
                return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), str) and bool(
                    re.match(pattern, x, re.IGNORECASE if case_insensitive is True else 0))
            elif op == "prefix":
                return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), str) and (
                    x.startswith(str(val)) if case_insensitive is not True else x.lower().startswith(str(val).lower()))
            elif op == "re":
                return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), str) and bool(
                    re.match(str(val), x, re.IGNORECASE if case_insensitive is True else 0))
            elif op in ("gt", "gte", "lt", "lte"):
                return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), (int, float)) and (
                        (op == "gt" and x > val) or
                        (op == "gte" and x >= val) or
                        (op == "lt" and x < val) or
                        (op == "lte" and x <= val))
            return lambda data: False

        return make_comparator(expr.operator, value)

    def matched(self, expr: Expression, data: Dict[str, Any], **variables: Any) -> bool:
        """
        用途: 判断单条字典数据是否匹配表达式。
        """
        comparator = self.transform(expr, **variables)
        return comparator(data)

    def matched_each(self, exprs: list[Expression], data: Dict[str, Any], **variables: Any) -> Dict[str, bool]:
        """
        用途: 返回一组表达式的匹配结果字典。
        """
        return {expr.name: self.matched(expr, data, **variables) for expr in exprs}

    def filter(self, expr: Expression, dataset: Iterable[Dict[str, Any]], **variables: Any) -> Iterator[Dict[str, Any]]:
        """
        用途: 从字典数据集过滤匹配的记录。
        """
        for item in dataset:
            if self.matched(expr, item, **variables):
                yield item


class ElasticsearchAdapter(Adapter):
    """
    用途: 针对 Elasticsearch 平台生成 DSL 查询。
    """

    def transform(self, expr: Expression, **variables: Any) -> str:
        value = self._resolve_value(expr.value, expr, **variables)
        if isinstance(value, list):
            value = [v.isoformat() if isinstance(v, datetime) else v for v in value]
        elif isinstance(value, datetime):
            value = value.isoformat()

        # Initialize unified DSL template
        dsl = {
            "query": {
                "bool": {
                    "must": [],
                    "must_not": [],
                    "should": []
                }
            }
        }

        time_zone = self._get_timezone(expr, **variables)
        time_zone_str = (
            f"{'+' if time_zone.utcoffset(datetime.now()).total_seconds() / 3600 >= 0 else '-'}{abs(int(time_zone.utcoffset(datetime.now()).total_seconds() / 3600)):02d}:00"
            if time_zone is not None else None)

        if expr.operator == "eq":
            if not isinstance(value, list):
                raise ValueError(f"eq value must be a list after resolution: {value}")
            term_query = {expr.key: value}
            dsl["query"]["bool"]["must"].append({"terms": term_query})
        elif expr.operator == "neq":
            if not isinstance(value, list):
                raise ValueError(f"neq value must be a list after resolution: {value}")
            term_query = {expr.key: value}
            dsl["query"]["bool"]["must_not"].append({"terms": term_query})
        elif expr.operator in ("gt", "gte", "lt", "lte"):
            range_query = {expr.operator: value}
            if time_zone_str is not None:
                range_query["time_zone"] = time_zone_str
            dsl["query"]["bool"]["must"].append({"range": {expr.key: range_query}})
        elif expr.operator == "range":
            if not isinstance(value, str):
                raise ValueError(f"range value must be str: {value}")
            match = re.match(r"^([\[\(])(.*),(.*)([\]\)])$", value)
            if not match:
                raise ValueError(f"Invalid range format: {value}")
            left_bracket, start, end, right_bracket = match.groups()
            parser = ESDateMathParser()
            tz = self._get_timezone(expr, **variables)
            start_val = start.strip()
            end_val = end.strip()
            if start_val.startswith("now") or re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", start_val):
                start = parser.parse(start_val, timezone=tz)
            else:
                start = self._normalize_value(start_val)
            if end_val.startswith("now") or re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", end_val):
                end = parser.parse(end_val, timezone=tz)
            else:
                end = self._normalize_value(end_val)
            if isinstance(start, datetime):
                start = start.isoformat()
            if isinstance(end, datetime):
                end = end.isoformat()
            range_query = {
                ("gte" if left_bracket == "[" else "gt"): start,
                ("lte" if right_bracket == "]" else "lt"): end
            }
            if time_zone_str is not None:
                range_query["time_zone"] = time_zone_str
            dsl["query"]["bool"]["must"].append({"range": {expr.key: range_query}})
        elif expr.operator == "wildcard":
            wildcard_query = {"value": value}
            if expr.extras and "case_insensitive" in expr.extras:
                case_insensitive = expr.extras["case_insensitive"]
                if isinstance(case_insensitive, str):
                    case_insensitive = case_insensitive.lower() == "true"
                wildcard_query["case_insensitive"] = case_insensitive
            dsl["query"]["bool"]["must"].append({"wildcard": {expr.key: wildcard_query}})
        elif expr.operator == "prefix":
            prefix_query = {"value": value}
            if expr.extras and "case_insensitive" in expr.extras:
                case_insensitive = expr.extras["case_insensitive"]
                if isinstance(case_insensitive, str):
                    case_insensitive = case_insensitive.lower() == "true"
                prefix_query["case_insensitive"] = case_insensitive
            dsl["query"]["bool"]["must"].append({"prefix": {expr.key: prefix_query}})
        elif expr.operator == "re":
            regexp_query = {"value": value}
            if expr.extras and "case_insensitive" in expr.extras:
                case_insensitive = expr.extras["case_insensitive"]
                if isinstance(case_insensitive, str):
                    case_insensitive = case_insensitive.lower() == "true"
                regexp_query["case_insensitive"] = case_insensitive
            dsl["query"]["bool"]["must"].append({"regexp": {expr.key: regexp_query}})

        return json.dumps(dsl, ensure_ascii=False)

    def matched(self, expr: Expression, data: SimpleDocument, **variables: Any) -> bool:
        if not isinstance(data, SimpleDocument):
            raise ValueError(f"data must be SimpleDocument: {data}")
        python_adapter = PythonAdapter()
        data_dict = data.to_dict() if hasattr(data, "to_dict") else {k: getattr(data, k, None) for k in dir(data) if
                                                                     not k.startswith("_")}
        return python_adapter.matched(expr, data_dict, **variables)

    def matched_each(self, exprs: list[Expression], data: SimpleDocument, **variables: Any) -> Dict[str, bool]:
        if not isinstance(data, SimpleDocument):
            raise ValueError(f"data must be SimpleDocument: {data}")
        python_adapter = PythonAdapter()
        data_dict = data.to_dict() if hasattr(data, "to_dict") else {k: getattr(data, k, None) for k in dir(data) if
                                                                     not k.startswith("_")}
        return python_adapter.matched_each(exprs, data_dict, **variables)

    def filter(self, expr: Expression, dataset: Iterable[SimpleDocument], **variables: Any) -> Iterator[SimpleDocument]:
        python_adapter = PythonAdapter()
        for item in dataset:
            data_dict = item.to_dict() if hasattr(item, "to_dict") else {k: getattr(item, k, None) for k in dir(item) if
                                                                         not k.startswith("_")}
            if python_adapter.matched(expr, data_dict, **variables):
                yield item


def adapter_factory(adapter: AdapterType) -> Adapter:
    """
    用途: 工厂函数，根据适配器类型创建实例。
    作用: 提供统一的适配器创建接口。
    """
    if adapter == "python":
        return PythonAdapter()
    elif adapter == "es":
        return ElasticsearchAdapter()
    raise ValueError(f"Unsupported adapter: {adapter}")
