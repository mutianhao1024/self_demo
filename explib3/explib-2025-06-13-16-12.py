# from __future__ import annotations
import dataclasses
import re
from json import JSONDecodeError
from typing import Any, Callable, Dict, Iterator, List, Literal, Optional, Tuple, Iterable
from datetime import datetime, timezone
import json
from abc import ABC, abstractmethod
import datetime as dt
from elasticsearch_dsl import Document, Keyword, Date, Object


class SimpleDocument(Document):
    create_user = Keyword(required=True)
    create_time = Date(required=True)
    probi_op = Object(required=True, properties={
        'op_time': Date(required=True)
    })


class ESDateMathParser:
    def __init__(self, format: Optional[str] = None) -> None:
        self._format = format

    def parse(self, expr: str, roundup_property: bool = False, timezone: Optional[dt.timezone] = None) -> dt.datetime:
        if expr.startswith("now"):
            # 使用当前时间，timezone 为 None 时不指定时区（模拟 ES 默认）
            time = dt.datetime.now(timezone if timezone else dt.timezone.utc)
            math_string = expr.removeprefix("now")
            return self._parse_math(math_string, time, roundup_property, timezone)
        try:
            # ISO 格式日期，timezone 为 None 时不指定时区
            parsed = dt.datetime.fromisoformat(expr.replace('Z', '+00:00'))
            if timezone:
                parsed = parsed.astimezone(timezone)
            return parsed
        except ValueError:
            raise ValueError(f"Invalid date math expression or datetime format: {expr}")

    def _parse_math(
            self, math_string: str, time: dt.datetime, roundup_property: bool, timezone: Optional[dt.timezone]
    ) -> dt.datetime:
        # 当 timezone 为 None 时，保持 time 的时区（或无时区）
        _datetime = time
        if timezone:
            _datetime = time.astimezone(timezone)
        iter_char = iter(math_string)
        while (char := next(iter_char, None)) is not None:
            round = False
            sign = 1
            if char == "/":
                round = True
            elif char == "+":
                sign = 1
            elif char == "-":
                sign = -1
            else:
                raise ValueError(f"Operator not supported for date math [{math_string}]")
            if (char := next(iter_char, None)) is None:
                raise ValueError(f"Truncated date math [{math_string}]")
            if not char.isdigit():
                value = 1
            else:
                value_chars = [char]
                while (char := next(iter_char, None)) is not None and char.isdigit():
                    value_chars.append(char)
                value = int("".join(value_chars))
            if round and value != 1:
                raise ValueError(f"Rounding `/` can only be used on single unit types [{math_string}]")
            if char is None:
                raise ValueError(f"Truncated date math [{math_string}]")
            if char == "y":
                if round:
                    _datetime = self._datetime_plus(_datetime, years=1 if roundup_property else 0).replace(
                        month=1, day=1, hour=0, minute=0, second=0, microsecond=0
                    )
                else:
                    _datetime = self._datetime_plus(_datetime, years=sign * value)
            elif char == "M":
                if round:
                    _datetime = self._datetime_plus(_datetime, months=1 if roundup_property else 0).replace(
                        day=1, hour=0, minute=0, second=0, microsecond=0
                    )
                else:
                    _datetime = self._datetime_plus(_datetime, months=sign * value)
            elif char == "w":
                if round:
                    _datetime = self._datetime_plus(_datetime, days=-_datetime.weekday()).replace(
                        hour=0, minute=0, second=0, microsecond=0
                    )
                    if roundup_property:
                        _datetime = self._datetime_plus(_datetime, weeks=1)
                else:
                    _datetime = self._datetime_plus(_datetime, weeks=sign * value)
            elif char == "d":
                if round:
                    _datetime = _datetime.replace(hour=0, minute=0, second=0, microsecond=0)
                    if roundup_property:
                        _datetime = self._datetime_plus(_datetime, days=1)
                else:
                    _datetime = self._datetime_plus(_datetime, days=sign * value)
            elif char in ("h", "H"):
                if round:
                    _datetime = _datetime.replace(minute=0, second=0, microsecond=0)
                    if roundup_property:
                        _datetime = self._datetime_plus(_datetime, hours=1)
                else:
                    _datetime = self._datetime_plus(_datetime, hours=sign * value)
            elif char == "m":
                if round:
                    _datetime = _datetime.replace(second=0, microsecond=0)
                    if roundup_property:
                        _datetime = self._datetime_plus(_datetime, minutes=1)
                else:
                    _datetime = self._datetime_plus(_datetime, minutes=sign * value)
            elif char == "s":
                if round:
                    _datetime = _datetime.replace(microsecond=0)
                    if roundup_property:
                        _datetime = self._datetime_plus(_datetime, seconds=1)
                else:
                    _datetime = self._datetime_plus(_datetime, seconds=sign * value)
            else:
                raise ValueError(f"Unit [{char}] not supported for date math [{math_string}]")
            if round and roundup_property:
                _datetime -= dt.timedelta(milliseconds=1)
        return _datetime

    @staticmethod
    def _datetime_plus(
            time: dt.datetime,
            *,
            years: int = 0,
            months: int = 0,
            weeks: int = 0,
            days: int = 0,
            hours: int = 0,
            minutes: int = 0,
            seconds: int = 0,
            microseconds: int = 0,
    ) -> dt.datetime:
        # 修复月份计算逻辑
        if months != 0:
            total_months = time.month + months - 1
            year_carry, month = divmod(total_months, 12)
            new_year = time.year + years + year_carry
            new_month = month + 1
            new_day = min(time.day, ESDateMathParser._max_day(new_month, new_year))
            time = time.replace(year=new_year, month=new_month, day=new_day)
        else:
            time = time.replace(year=time.year + years)

        time += dt.timedelta(
            weeks=weeks, days=days, hours=hours, minutes=minutes, seconds=seconds, microseconds=microseconds
        )
        return time

    @staticmethod
    def _max_day(month: int, year: int) -> int:
        if month in (1, 3, 5, 7, 8, 10, 12):
            return 31
        elif month != 2:
            return 30
        else:
            return 29 if year % 4 == 0 and year % 100 != 0 or year % 400 == 0 else 28


OPERATORS = ["eq", "neq", "lt", "lte", "gt", "gte", "range", "wildcard", "re", "prefix"]
AdapterType = Literal["es", "python"]


@dataclasses.dataclass
class Expression:
    name: str
    key: str
    operator: str
    value: Any
    extras: Optional[Dict[str, Any]] = None

    def __post_init__(self):
        """验证运算符和值的格式"""
        if self.operator not in OPERATORS:
            raise ValueError(f"Invalid operator: {self.operator}. Must be one of {OPERATORS}")

        # eq/neq: 允许单个值或列表
        if self.operator in ("eq", "neq"):
            if not isinstance(self.value, list):
                raise ValueError(f"{self.operator} value must be a list: {self.value}")
            if not all(isinstance(v, (int, float, str)) for v in self.value):
                raise ValueError(f"{self.operator} value list must contain int, float, or str: {self.value}")

        # wildcard/prefix/re: 需要字符串
        elif self.operator in ("wildcard", "prefix", "re"):
            if not isinstance(self.value, str):
                raise ValueError(f"{self.operator} value must be str: {self.value}")

        # lt/lte/gt/gte: 需要单个整数或字符串
        elif self.operator in ("lt", "lte", "gt", "gte"):
            if not isinstance(self.value, (int, str)):
                raise ValueError(f"{self.operator} value must be int or str: {self.value}")

        # range: 要求字符串格式为 [a,b]、(a,b]、[a,b) 或 (a,b)
        elif self.operator == "range":
            if not isinstance(self.value, str):
                raise ValueError(f"range value must be str: {self.value}")
            if not re.match(r"^[\[\(].*,.*[\]\)]$", self.value):
                raise ValueError(f"range value must be in format [a,b], (a,b], [a,b), or (a,b): {self.value}")

    def transform(self, adapter: AdapterType, **variables: Any) -> Any:
        adapter_instance = adapter_factory(adapter)
        return adapter_instance.transform(self, **variables)

    def matched(self, adapter: AdapterType, data: Any, **variables: Any) -> bool:
        adapter_instance = adapter_factory(adapter)
        return adapter_instance.matched(self, data, **variables)

    @classmethod
    def matched_each(cls, adapter: AdapterType, exprs: List['Expression'], data: Any, **variables: Any) -> Dict[
        str, bool]:
        adapter_instance = adapter_factory(adapter)
        return adapter_instance.matched_each(exprs, data, **variables)

    def filter(self, adapter: AdapterType, dataset: Any, **variables: Any) -> Iterator[Any]:
        """
        用途: 从数据集中过滤满足表达式的数据。
        作用: 提供统一的数据过滤接口。
        """
        adapter_instance = adapter_factory(adapter)
        return adapter_instance.filter(self, dataset, **variables)

    def filter(self, adapter: AdapterType, dataset: Any, **variables: Any) -> Iterator[Any]:
        """
        用途: 从数据集中过滤满足表达式的数据。
        作用: 提供统一的数据过滤接口。
        """
        adapter_instance = adapter_factory(adapter)
        return adapter_instance.filter(self, dataset, **variables)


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
            return timezone(dt.timedelta(hours=hours))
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
        case_insensitive = expr.extras.get("case_insensitive") if expr.extras and "case_insensitive" in expr.extras else None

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
                if isinstance(val, list):
                    return lambda data: self._get_nested_value(data, expr.key) in val
                if case_insensitive is True and isinstance(val, str):
                    return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), str) and x.lower() == val.lower()
                return lambda data: self._get_nested_value(data, expr.key) == val
            elif op == "neq":
                if isinstance(val, list):
                    return lambda data: self._get_nested_value(data, expr.key) not in val
                if case_insensitive is True and isinstance(val, str):
                    return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), str) and x.lower() != val.lower()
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

        query = {}
        time_zone = self._get_timezone(expr, **variables)
        time_zone_str = (
            f"{'+' if time_zone.utcoffset(datetime.now()).total_seconds() / 3600 >= 0 else '-'}{abs(int(time_zone.utcoffset(datetime.now()).total_seconds() / 3600)):02d}:00"
            if time_zone is not None else None)

        if expr.operator in ("eq", "neq"):
            if not isinstance(value, list):
                raise ValueError(f"{expr.operator} value must be a list after resolution: {value}")
            term_query = {expr.key: {"value": value}}
            # Only include case_insensitive if explicitly provided
            if expr.extras and "case_insensitive" in expr.extras:
                term_query[expr.key]["case_insensitive"] = expr.extras["case_insensitive"]
            if expr.operator == "eq":
                query = {"terms": term_query}
            else:
                query = {"bool": {"must_not": {"terms": term_query}}}
        elif expr.operator in ("gt", "gte", "lt", "lte"):
            range_query = {expr.operator: value}
            if time_zone_str is not None:
                range_query["time_zone"] = time_zone_str
            query = {"range": {expr.key: range_query}}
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
            query = {"range": {expr.key: range_query}}
        elif expr.operator == "wildcard":
            query = {"wildcard": {expr.key: {"value": value}}}
            if expr.extras and "case_insensitive" in expr.extras:
                query["wildcard"][expr.key]["case_insensitive"] = expr.extras["case_insensitive"]
        elif expr.operator == "prefix":
            query = {"prefix": {expr.key: {"value": value}}}
            if expr.extras and "case_insensitive" in expr.extras:
                query["prefix"][expr.key]["case_insensitive"] = expr.extras["case_insensitive"]
        elif expr.operator == "re":
            query = {"regexp": {expr.key: {"value": value}}}
            if expr.extras and "case_insensitive" in expr.extras:
                query["regexp"][expr.key]["case_insensitive"] = expr.extras["case_insensitive"]
        return json.dumps({"query": query}, ensure_ascii=False)

    def matched(self, expr: Expression, data: SimpleDocument, **variables: Any) -> bool:
        """
        用途: 判断单条 SimpleDocument 是否匹配表达式（本地模拟）。
        """
        python_adapter = PythonAdapter()
        data_dict = data.to_dict() if hasattr(data, "to_dict") else {k: getattr(data, k, None) for k in dir(data) if
                                                                     not k.startswith("_")}
        return python_adapter.matched(expr, data_dict, **variables)

    def matched_each(self, exprs: list[Expression], data: SimpleDocument, **variables: Any) -> Dict[str, bool]:
        """
        用途: 返回一组表达式的匹配结果字典。
        """
        python_adapter = PythonAdapter()
        data_dict = data.to_dict() if hasattr(data, "to_dict") else {k: getattr(data, k, None) for k in dir(data) if
                                                                     not k.startswith("_")}
        return python_adapter.matched_each(exprs, data_dict, **variables)

    def filter(self, expr: Expression, dataset: Iterable[SimpleDocument], **variables: Any) -> Iterator[SimpleDocument]:
        """
        用途: 从 SimpleDocument 数据集过滤匹配的记录（本地模拟）。
        """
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


# 测试脚本
class SimpleUser(SimpleDocument):
    name = Keyword(required=True)
    email = Keyword(required=True)
    phone = Keyword()
    age = Keyword()
    gender = Keyword()
    city = Keyword()

    class Index:
        name = "probi_user"
        settings = {"number_of_replicas": 0, "number_of_shards": 1}
        metadata_name = "probi_user-system"


# def run_tests():
#     data_dicts = [
#         {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": "北京"},
#         {"name": "Bob", "email": "bob@example.com", "age": 17, "gender": "男", "city": "上海"},
#         {"name": "Charlie", "email": "charlie@example.com", "age": 30, "gender": "女", "city": "北京"},
#         {"name": "David", "email": "david@example.com", "age": 22, "gender": "男", "city": "广州"}
#     ]
#     data_docs = [SimpleUser(**d) for d in data_dicts]
#     exprs = [
#         Expression("age_filter", "age", "gt", 18, {}),
#         Expression("gender_filter", "gender", "eq", "女", {"case_insensitive": True}),
#         Expression("city_filter", "city", "eq", "北京", {})
#     ]
#
#     print("=== Testing Requirement 1: Transform Expressions ===\n")
#     for expr in exprs:
#         print(f"\nExpression: {expr.name} ({expr.key} {expr.operator} {expr.value})")
#         try:
#             python_comp = expr.transform("python")
#             print(
#                 f"Python Comparator: {python_comp}")  # Python Comparator: <function PythonAdapter.transform.<locals>.make_comparator.<locals>.<lambda> at 0x000001D77834B160>
#             es_dsl = expr.transform("es")
#             print(f"ES DSL: {es_dsl}")  # ES DSL: {"query": {"range": {"age": {"gt": 18, "time_zone": "+00:00"}}}}
#         except Exception as e:
#             print(f"Transform Error: {e}")
#
#     print("\n=== Testing Requirement 2: Match Expressions (matched_each) ===\n")
#     test_data_dict = data_dicts[0]
#     test_data_doc = data_docs[0]
#     print(
#         f"Testing data: {test_data_dict}")  # Testing data: {'name': 'Alice', 'email': 'alice@example.com', 'age': 25, 'gender': '女', 'city': '北京'}
#     try:
#         # 单表达式测试
#         for ex in exprs:
#             python_matches = ex.matched_each("python", test_data_dict)
#             print(f"Python Matched Each (single): {python_matches}")
#             es_matches = ex.matched_each("es", test_data_doc)
#             print(f"ES Matched Each (single): {es_matches}")
#         # 多表达式测试
#         python_matches = exprs[0].matched_each("python", test_data_dict, exprs=exprs)
#         print(f"Python Matched Each (all): {python_matches}")
#         es_matches = exprs[0].matched_each("es", test_data_doc, exprs=exprs)
#         print(f"ES Matched Each (all): {es_matches}")
#     except Exception as e:
#         print(f"Matched Each Error: {e}")
#
#     print("\n=== Testing Requirement 3: Filter Data (filter) ===\n")
#     for expr in exprs:
#         print(f"\nFiltering with: {expr.name} ({expr.key} {expr.operator} {expr.value})")
#         try:
#             python_filtered = list(expr.filter("python", data_dicts))
#             print(f"Python Filtered: {[d['name'] for d in python_filtered]}")
#             es_filtered = list(expr.filter("es", data_docs))
#             print(f"ES Filtered: {[d.name for d in es_filtered]}")
#             print(python_filtered)
#             print(es_filtered)
#         except Exception as e:
#             print(f"Filter Error: {e}")
#
#     expr = Expression("age_filter", "age", "gt", 18, {})
#     python_comp = expr.transform("python", date_ref="2025-01-01")
#     print(python_comp)
#
#     data = {"name": "Alice", "age": 25, "gender": "女"}
#     result = expr.matched("python", data)
#     doc = SimpleUser(**data)
#     es_result = expr.matched("es", doc)
#     print(f"python matched result：{result}")  # True
#     print(f"es matched result：{es_result}")  # True
#
#     # 单表达式
#     result = expr.matched_each("python", data)
#     print(result)  # {'age_filter': True}
#     # 多表达式
#     exprs = [
#         Expression("age_filter", "age", "gt", 18, {}),
#         Expression("gender_filter", "gender", "eq", "女", {"case_insensitive": True})
#     ]
#     all_results = expr.matched_each("python", data, exprs=exprs)
#     print(all_results)  # {'age_filter': True, 'gender_filter': True}
#
#     dataset = [{"name": "Alice", "age": 25}, {"name": "Bob", "age": 17}]
#     filtered = list(expr.filter("python", dataset))
#     docs = [SimpleUser(**d) for d in dataset]
#     es_filtered = list(expr.filter("es", docs))
#
#     print(filtered)  # [{'name': 'Alice', 'age': 25}]
#     print(es_filtered)  # [SimpleUser()]
#     for user in es_filtered:
#         print(f"Name: {user.name}, Age: {user.age}")  # Name: Alice, Age: 25
#
#     expr_date = Expression("date_filter", "date", "gt", "now-7M", {"time_zone": "+08:00"})
#     print(expr_date.transform("es"))
#
# if __name__ == "__main__":
#     run_tests()


# 测试脚本
# def run_tests():
#     print("=== Testing ElasticsearchAdapter All Branches ===")
#
#     # 测试数据
#     data = SimpleDocument(
#         create_user="Alice",
#         create_time=datetime(2025, 1, 1, tzinfo=timezone.utc),
#         probi_op={"op_time": datetime(2025, 1, 2, tzinfo=timezone.utc)}
#     )
#     dataset = [
#         SimpleDocument(create_user="Alice", create_time=datetime(2025, 1, 1, tzinfo=timezone.utc),
#                        probi_op={"op_time": datetime(2025, 1, 2, tzinfo=timezone.utc)}),
#         SimpleDocument(create_user="Bob", create_time=datetime(2024, 1, 1, tzinfo=timezone.utc),
#                        probi_op={"op_time": datetime(2024, 1, 2, tzinfo=timezone.utc)})
#     ]
#     user_data = SimpleUser(name="Alice", email="alice@example.com", age=25, gender="女", city="北京")
#     user_dataset = [
#         SimpleUser(name="Alice", email="alice@example.com", age=25, gender="女", city="北京"),
#         SimpleUser(name="Bob", email="bob@example.com", age=17, gender="男", city="上海")
#     ]
#
#     # 测试 transform 分支
#     print("\nTest transform:")
#     # 分支 1: datetime 值
#     expr1 = Expression("date_filter", "create_time", "gte", "now-1d", {})
#     dsl1 = expr1.transform("es", time_zone="+08:00")
#     print(
#         f"Date DSL: {dsl1}")  # {"query": {"range": {"create_time": {"gte": "2025-06-11T10:36:14.631294+08:00", "time_zone": "+08:00"}}}}
#
#     # 分支 2: list 值 (datetime)
#     expr2 = Expression("range_filter", "probi_op.op_time", "range", ["now-2d", "now"], {})
#     dsl2 = expr2.transform("es")
#     print(
#         f"List DSL2: {dsl2}")  # {"query": {"range": {"probi_op.op_time": {"gte": "2025-06-10T02:36:14.631294+00:00", "lte": "2025-06-12T02:36:14.631294+00:00"}}}
#
#     expr_date = Expression("range_filter", "probi_op.op_time", "range", ["2025-05-10", "2025-06-11"], {})
#     dsl_date = expr_date.transform("es")
#     print(f"List DSL: {dsl_date}")
#
#     # 分支 2.2: 非 datetime 列表
#     expr3 = Expression("range_filter", "age", "range", [10, 20], {})
#     dsl3 = expr3.transform("es")
#     print(
#         f"Non-datetime list DSL: {dsl3}")  # {"query": {"range": {"age": {"gte": 10, "lte": 20}}}}
#
#     # 分支 3: 负时区
#     expr4 = Expression("date_filter", "create_time", "gte", "now", {"time_zone": "-05:00"})
#     dsl4 = expr4.transform("es")
#     print(
#         f"Negative timezone DSL: {dsl4}")  # {"query": {"range": {"create_time": {"gte": "2025-06-11T21:36:14.631294-05:00", "time_zone": "-05:00"}}}}
#
#     # 分支 4-10: 运算符
#     operators = [
#         ("eq", "Alice", {"case_insensitive": True}),
#         ("neq", "Bob", None),
#         ("gt", 18, None),
#         ("gte", 18, None),
#         ("lt", 30, None),
#         ("lte", 30, None),
#         ("wildcard", "Al*ce", {"case_insensitive": True}),
#         ("prefix", "Al", None),
#         ("re", "^A.*e$", None)
#     ]
#     for op, val, extras in operators:
#         expr = Expression(f"{op}_filter", "name" if op in ("eq", "neq", "wildcard", "prefix", "re") else "age", op, val,
#                           extras)
#         dsl = expr.transform("es")
#         print(f"{op} DSL: {dsl}")
#         """
#         eq DSL: {"query": {"term": {"name": {"value": "Alice", "case_insensitive": true}}}}
#         neq DSL: {"query": {"bool": {"must_not": {"term": {"name": {"value": "Bob", "case_insensitive": false}}}}}}
#         gt DSL: {"query": {"range": {"age": {"gt": 18}}}}
#         gte DSL: {"query": {"range": {"age": {"gte": 18}}}}
#         lt DSL: {"query": {"range": {"age": {"lt": 30}}}}
#         lte DSL: {"query": {"range": {"age": {"lte": 30}}}}
#         wildcard DSL: {"query": {"wildcard": {"name": {"value": "Al*ce", "case_insensitive": true}}}}
#         prefix DSL: {"query": {"prefix": {"name": {"value": "Al", "case_insensitive": false}}}}
#         re DSL: {"query": {"regexp": {"name": {"value": "^A.*e$", "case_insensitive": false}}}}
#         """
#
#     # 分支 7.1: range 错误
#     expr5 = Expression("range_filter", "age", "range", 10, {})
#     try:
#         expr5.transform("es")
#     except ValueError:
#         print("Range error: Passed")
#
#     # 测试 matched 分支
#     print("\nTest matched:")
#     # 分支 1: to_dict 存在
#     expr = Expression("age_filter", "age", "gt", 18, {})
#     result = expr.matched("es", user_data)
#     print(f"Matched with to_dict: {result}")  # True
#
#     # # 分支 2: to_dict 不存在
#     # class NoToDictDocument(SimpleDocument):
#     #     def __init__(self, **kwargs):
#     #         for k, v in kwargs.items():
#     #             setattr(self, k, v)
#     # no_dict_data = NoToDictDocument(age="25")
#     # result = expr.matched("es", no_dict_data)
#     # print(f"Matched without to_dict: {result}")
#
#     # 测试 matched_each 分支
#     print("\nTest matched_each:")
#     exprs = [
#         Expression("age_filter", "age", "gt", 18, {}),
#         Expression("city_filter", "city", "eq", "北京", {"case_insensitive": True})
#     ]
#     result = exprs[0].matched_each("es", user_data, exprs=exprs)
#     print(f"Matched each: {result}")  # Matched each: {'age_filter': True, 'city_filter': True}
#
#     # 测试 filter 分支
#     print("\nTest filter:")
#     filtered = list(expr.filter("es", user_dataset))
#     print(expr)
#     print(f"Filtered: {[d.name for d in filtered]}")
#     # assert [d.name for d in filtered] == ["Alice"], "Filter match branch failed"
#
#     # 不匹配
#     expr2 = Expression("age_filter", "age", "gt", 30, {})
#     filtered2 = list(expr2.filter("es", user_dataset))
#     print(f"Filtered (none): {filtered2}")  # []
#     # assert filtered2 == [], "Filter no match branch failed"
#
#     # 测试 _resolve_value 分支
#     print("\nTest _resolve_value:")
#     adapter = ElasticsearchAdapter()
#     adapter_python = PythonAdapter()
#     # 分支 1: 变量占位
#     expr = Expression("city_filter", "city", "eq", "{{city}}", "")
#     value = adapter._resolve_value(expr.value, expr, city="上海")
#     print(f"Variable value: {value}")  # Variable value: 上海
#     # assert value == "上海", "Variable branch failed"
#
#     # 分支 1.1: 变量不存在
#     try:
#         adapter._resolve_value(expr.value, expr)
#         # assert False, "Variable missing branch failed"
#     except ValueError:
#         print("Variable missing: OK")
#
#     # 分支 2.1: 引用字符串
#     expr = Expression("name_filter", "name", "eq", '"Alice"', {})
#     value = adapter._resolve_value(expr.value, expr)
#     print(f"Quoted string: {value}")  # Quoted string: Alice
#     # assert value == "Alice", "Quoted string branch failed"
#
#     # 分支 2.2: JSON 数组
#     expr = Expression("range_filter", "age", "range", "[10, 20]", {})
#     value = adapter._resolve_value(expr.value, expr)
#     print(f"JSON array: {value}")  # JSON array: [10, 20]
#     # assert value == [10, 20], "JSON array branch failed"
#
#     # 分支 2.2.1: 单元素
#     expr = Expression("age_filter", "age", "eq", "[18]", {})
#     value = adapter._resolve_value(expr.value, expr)
#     print(f"Single element: {value}")  # Single element: 18
#     # assert value == 18, "Single element branch failed"
#
#     # 分支 2.2.2: 无效 JSON
#     expr = Expression("invalid_filter", "key", "eq", "[invalid", {})
#     value = adapter._resolve_value(expr.value, expr)
#     print(f"Invalid JSON: {value}")  # Invalid JSON: [invalid
#     # assert value == "[invalid", "Invalid JSON branch failed"
#
#     # 分支 2.3: 日期表达式
#     expr = Expression("date_filter", "create_time", "gte", "now-1d", {})
#     value = adapter._resolve_value(expr.value, expr)
#     print(f"Date value: {value.date()}")  # Date value: 2025-06-11
#     # 动态日期，检查是否为昨天
#     today = datetime.now(timezone.utc).date()
#     # assert value.date() <= today, "Date branch failed"
#
#     # 分支 2.3: ISO 日期
#     expr = Expression("date_filter", "create_time", "gte", "2025-01-01T00:00:00Z", {})
#     value = adapter._resolve_value(expr.value, expr)
#     print(f"ISO date: {value}")  # ISO date: 2025-01-01 00:00:00+00:00
#     # assert value == datetime(2025, 1, 1, tzinfo=timezone.utc), "ISO date branch failed"
#
#     # 分支 2.4: 无效日期
#     expr = Expression("invalid_filter", "key", "eq", "invalid_date", {})
#     value = adapter._resolve_value(expr.value, expr)
#     print(f"Invalid date: {value}")  # Invalid date: invalid_date
#     # assert value == "invalid_date", "Invalid date branch failed"
#
#     # 分支 3: 非字符串
#     expr = Expression("age_filter", "age", "gt", 18, {})
#     value = adapter._resolve_value(expr.value, expr)
#     print(f"Non-string: {value}")  # Non-string: 18
#     # assert value == 18, "Non-string branch failed"
#
#     # 测试 _get_timezone
#     print("\nTest _get_timezone:")
#     # 分支 1
#     expr = Expression("date_filter", "create_time", "gte", "now", {"time_zone": "+08:00"})
#     tz = adapter._get_timezone(expr)
#     print(f"Extras timezone: {tz}")  # tras timezone: UTC+08:00
#     # assert tz == timezone(dt.timedelta(hours=8)), "Extras timezone branch failed"
#
#     # 分支 2
#     expr = Expression("date_filter", "create_time", "gte", "now", {})
#     tz = adapter._get_timezone(expr, time_zone="-05:00")
#     print(f"Variables timezone: {tz}")  # Variables timezone: UTC-05:00
#     # assert tz == timezone(dt.timedelta(hours=-5)), "Variables timezone branch failed"
#
#     # 分支 3
#     tz = adapter._get_timezone(None)
#     print(f"Default UTC: {tz}")  # Default UTC: UTC
#     # assert tz == timezone.utc, "Default UTC branch failed"
#
#     # 分支 4  时区传入非法值，也会默认使用 UTC 时区
#     expr = Expression("invalid_filter", "key", "eq", "", {"time_zone": "invalid"})
#     tz = adapter._get_timezone(expr)
#     print(f"Invalid timezone: {tz}")
#     # assert tz == timezone.utc, "Invalid timezone branch failed"
#
#     # 测试 ESDateMathParser
#     print("\nTest ESDateMathParser:")
#     parser = ESDateMathParser()
#     # 分支 1: now-1d
#     result = parser.parse("now-1d")
#     print(f"Now-1d: {result.date()}")  # Now-1d: 2025-06-11
#     # assert result.date() <= today, "Now-1d branch failed"
#
#     # 分支 2: ISO 日期
#     result = parser.parse("2025-01-01T00:00:00Z")
#     print(f"ISO date: {result}")  # ISO date: 2025-01-01 00:00:00+00:00
#     # assert result == datetime(2025, 1, 1, tzinfo=timezone.utc), "ISO date parser branch failed"
#
#     # 分支 3: 无效日期
#     try:
#         parser.parse("invalid")
#         # assert False, "Invalid date branch failed"
#     except ValueError:
#         print("Invalid date parser: Passed")
#
#     # _parse_math 分支
#     exprs = [
#         "+1y", "-1M", "-1d", "+1w", "-1h", "+1m", "+1s", "/d"
#     ]
#     for expr in exprs:
#         """
#         Math expr +1y: 2026-06-12 02:58:55.073200+00:00
#         Math expr -1M: 2025-05-12 02:58:55.073200+00:00
#         Math expr -1d: 2025-06-11 02:58:55.073200+00:00
#         Math expr +1w: 2025-06-19 02:58:55.073200+00:00
#         Math expr -1h: 2025-06-12 01:58:55.073200+00:00
#         Math expr +1m: 2025-06-12 02:59:55.073200+00:00
#         Math expr +1s: 2025-06-12 02:58:56.073200+00:00
#         Math expr /d: 2025-06-12 00:00:00+00:00
#         """
#         result = parser.parse(f"now{expr}")
#         print(f"Math expr {expr}: {result}")
#         # assert isinstance(result, datetime), f"Math expr {expr} failed"
#
#     # 分支 4: 5: 8: 17
#     try:
#         parser.parse("now*1d")
#         # assert False, "Invalid operator branch failed"
#     except ValueError:
#         print("Invalid operator: Passed")
#
#     try:
#         parser.parse("now+")
#         # assert False, "Truncated branch failed"
#     except ValueError:
#         print("Truncated: Passed")
#
#     try:
#         parser.parse("now+2d/d")
#         # assert False, "Rounding error branch failed"
#     except ValueError:
#         print("Rounding error: Passed")
#
#     try:
#         parser.parse("now+1x")
#         # assert False, "Invalid unit branch failed"
#     except ValueError:
#         print("Invalid unit: Passed")
#
#     print("All tests passed!\n")
#
#     date_dict_nested = {
#         "user": {
#             "name": "Bob",
#             "details": {"age": 30}
#         }
#     }
#
#     expr_details_age = Expression("details_age", "user.name", "eq", "Bob")
#     python_transform = adapter_python.transform(expr_details_age, **date_dict_nested)
#     result = python_transform(date_dict_nested)
#     print(python_transform)
#     print(result)
#
#
# if __name__ == "__main__":
#     run_tests()

# data_dicts = {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": "北京"}
#
# data_simple_document = SimpleUser(**data_dicts)

# 单条数据 匹配单个表达式
# expr = Expression("age_filter", "age", "gt", 18, {})
# python_matches = expr.matched("python", data_dicts)
# print(f"Python Matched: {python_matches}")
# es_matches = expr.matched("es", data_simple_document)
# print(f"ES Matched: {es_matches}")

# exprs = [
#     Expression("age_filter", "age", "gt", 18, {}),
#     Expression("gender_filter", "gender", "eq", "女", {"case_insensitive": True}),
#     Expression("city_filter", "city", "eq", "北京", {})
# ]
# python_matches = exprs[0].matched_each("python", data_dicts, exprs=exprs)
# print(f"Python Matched Each: {python_matches}")
# es_matches = exprs[0].matched_each("es", data_simple_document, exprs=exprs)
# print(f"ES Matched Each: {es_matches}")

# 多个条件
# exprs = ExpressionList([
#     Expression("age_filter", "age", "gt", 18, {}),
#     Expression("gender_filter", "gender", "eq", "女", {"case_insensitive": True}),
#     Expression("city_filter", "city", "eq", "北京", {})
# ])
# python_matches = exprs.matched_each("python", data_dicts)
# print(f"Python Matched Each: {python_matches}")
# es_matches = exprs.matched_each("es", data_simple_document)
# print(f"es Matched Each: {es_matches}")


# # 单条数据 匹配 多个表达式
# data_dicts = {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": "北京"}
#
# # 转化为 SimpleUser 对象
# data_simple_document = SimpleUser(**data_dicts)
#
# # 表达式组
# exprs = [
#     Expression("age_filter", "age", "gt", 18, {}),
#     Expression("gender_filter", "gender", "eq", "女", {"case_insensitive": True}),
#     Expression("city_filter", "city", "eq", "北京", {})
# ]
#
# # 使用类方法调用 matched_each
# python_matches = Expression.matched_each("python", exprs, data_dicts)
# print(f"Python Matched Each: {python_matches}")
# es_matches = Expression.matched_each("es", exprs, data_simple_document)
# print(f"ES Matched Each: {es_matches}")
#
# # 测试filter
# expr = Expression("age_filter", "age", "gt", 18)
# dataset = [{"name": "Alice", "age": 25}, {"name": "Bob", "age": 20}]
# filtered = list(expr.filter("python", dataset))  # 打印[{'name': 'Alice', 'age': 25}, {'name': 'Bob', 'age': 20}]
# docs = [SimpleUser(**d) for d in dataset]
# print(filtered)
#
# for user in expr.filter("es", docs):
#     print(f"Name: {user.name}, Age: {user.age}")  # 获取SimpleUSer字段

def run_tests():
    # print("=== Testing matched_each and new formats ===")
    #
    # # Test data
    # data_dicts = {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": "北京"}
    # data_simple_document = SimpleUser(**data_dicts)
    #
    # # Expression group
    # exprs = [
    #     Expression("age_filter", "age", "eq", [18, 25]),  # Multi-value eq
    #     Expression("gender_filter", "gender", "eq", ["女"], {"case_insensitive": True}),
    #     Expression("city_filter", "city", "neq", ["上海", "广州"]),  # Multi-value neq
    #     Expression("name_filter", "name", "wildcard", "Ali*"),
    #     Expression("range_filter", "age", "range", "[20,30]"),  # Closed range
    #     Expression("open_range_filter", "age", "range", "(18,30)"),  # Open range
    # ]
    #
    # # Test matched_each
    # python_matches = Expression.matched_each("python", exprs, data_dicts)
    # print(f"Python Matched: {python_matches}")
    # es_matches = Expression.matched_each("es", exprs, data_simple_document)
    # print(f"ES Matched: {es_matches}")
    #
    # # Test date expression
    # adapter = PythonAdapter()
    # expr = Expression("date_filter", "create_time", "gte", "now-1d", {})
    # value = adapter._resolve_value(expr.value, expr)
    # print(f"Date value: {value.date()}")
    #
    # # Test DSL output
    # print("=== Testing DSL ===")
    # for expr in exprs:
    #     dsl = expr.transform("es")
    #     print(f"{expr.name} DSL: {dsl}")
    #
    # print("All tests passed!")
    #
    # # time_range = Expression("time_range", "create_time", "range", "[now-1d, now]")
    # time_range = Expression("time_range", "create_time", "range", "(now-1d, now]")
    # print(time_range.transform("es"))
    # python_time_range = time_range.transform("python")
    # print(python_time_range)
    # data_python_time_range = {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": "北京",
    #                           "create_time": "2025-06-15T02:50:25"}
    #
    # print(python_time_range(data_python_time_range))
    #
    # expr = Expression("city_filter", "city", "eq", ["{{city}}"])  # 格式需要双花括号
    # es_dsl = expr.transform("es", city="上海")
    # print(es_dsl)
    #
    # expr_date = Expression("date_filter", "date", "gt", "now-7M", {"time_zone": "+08:00"})
    # print(expr_date.transform("es"))
    #
    # expr_date = Expression("range_filter", "probi_op.op_time", "range", "[2025-05-10, 2025-06-11]")
    # dsl_date = expr_date.transform("es")
    # print(dsl_date)
    #
    # expr2 = Expression("range_filter", "probi_op.op_time", "range", "[now-2d, now]", {})
    # dsl2 = expr2.transform("es")
    # print(dsl2)
    #
    #
    # python_adapter = PythonAdapter()
    # date_dict_nested = {
    #     "user": {
    #         "name": "Bob",
    #         "details": {"age": 30}
    #     }
    # }
    #
    # expr_details_age = Expression("details_age", "user.details.age", "eq", [30,50])
    # python_transform = python_adapter.transform(expr_details_age, **date_dict_nested)
    # print(python_transform(date_dict_nested))
    #
    # expr = Expression("age_filter", "age", "gt", 18)
    # data = {"name": "Alice", "age": 25, "gender": "女"}
    # result = expr.matched("python", data)  # 打印：True
    # print(result)
    # es_data = SimpleUser(**data)
    # result_es = expr.matched("es", es_data)  # 打印：True
    # print(result_es)

    print("=== Testing matched_each ===")
    data_dicts = {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": "北京"}

    # 转化为 SimpleUser 对象
    data_simple_document = SimpleUser(**data_dicts)

    # # 表达式组
    # exprs = [
    #     Expression("age_filter", "age", "gt", 18, {}),
    #     Expression("gender_filter", "gender", "eq", ["女"], {"case_insensitive": True}),
    #     Expression("city_filter", "city", "eq", ["北京"], {})
    # ]
    #
    # # 使用类方法调用 matched_each
    # python_matches = Expression.matched_each("python", exprs, data_dicts)
    # print(f"Python Matched Each: {python_matches}")
    # es_matches = Expression.matched_each("es", exprs, data_simple_document)
    # print(f"ES Matched Each: {es_matches}")

    eq_expr = Expression("eq_filter", "name", "eq", ["Alice", "Bob"])
    print(eq_expr.transform("python"))
    print(eq_expr.transform("es"))

    expr_re = Expression("re_filter", "name", "re", "^A.*")
    print(expr_re.transform("python"))
    print(expr_re.transform("es"))

    expr_lt = Expression("lt_filter", "age", "lt", 30)
    print(expr_lt.transform("python"))
    print(expr_lt.transform("es"))

    expr_range = Expression("range_filter", "age", "range", "[18,30]")
    print(expr_range.transform("python"))
    print(expr_range.transform("es"))

if __name__ == "__main__":
    run_tests()
