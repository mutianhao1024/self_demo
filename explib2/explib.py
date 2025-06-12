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
            time = dt.datetime.now(timezone if timezone else dt.timezone.utc)
            math_string = expr.removeprefix("now")
            return self._parse_math(math_string, time, roundup_property, timezone)
        try:
            return dt.datetime.fromisoformat(expr.replace('Z', '+00:00')).astimezone(timezone or dt.timezone.utc)
        except ValueError:
            raise ValueError(f"Invalid date math expression or datetime format: {expr}")

    def _parse_math(
            self, math_string: str, time: dt.datetime, roundup_property: bool, timezone: Optional[dt.timezone]
    ) -> dt.datetime:
        _datetime = time.astimezone(timezone if timezone else dt.timezone.utc)
        iterchar = iter(math_string)
        while (char := next(iterchar, None)) is not None:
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
            if (char := next(iterchar, None)) is None:
                raise ValueError(f"Truncated date math [{math_string}]")
            if not char.isdigit():
                value = 1
            else:
                value_chars = [char]
                while (char := next(iterchar, None)) is not None and char.isdigit():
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

    def transform(self, adapter: AdapterType, **variables: Any) -> Any:
        adapter_instance = adapter_factory(adapter)
        return adapter_instance.transform(self, **variables)

    def matched(self, adapter: AdapterType, data: Any, **variables: Any) -> bool:
        adapter_instance = adapter_factory(adapter)
        return adapter_instance.matched(self, data, **variables)

    def matched_each(self, adapter: AdapterType, data: Any, exprs: 'List[Expression]' = None, **variables: Any) -> Dict[
        str, bool]:
        adapter_instance = adapter_factory(adapter)
        exprs = exprs or [self]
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
    """
    用途: 定义抽象基类 Adapter，为所有适配器（如 PythonAdapter, ElasticsearchAdapter）提供统一接口。
    作用: 确保适配器实现一致的方法，支持多平台扩展。
    """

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
        if isinstance(value, str) and value.startswith("{{") and value.endswith("}}"):
            var_name = value[2:-2]
            if var_name not in variables:
                raise ValueError(f"Variable {var_name} not provided")
            return variables[var_name]
        elif isinstance(value, str):
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            if value.startswith("[") and value.endswith("]"):
                try:
                    parsed = json.loads(value)
                    if isinstance(parsed, list) and len(parsed) == 1:
                        return parsed[0]
                    return parsed
                except JSONDecodeError:
                    pass
            if value.startswith("now") or re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", value):
                try:
                    parser = ESDateMathParser()  # 假设已定义
                    tz = self._get_timezone(expr, **variables)
                    return parser.parse(value, timezone=tz)
                except ValueError:
                    return value
            return value
        return value

    def _get_timezone(self, expr: Optional[Expression] = None, **variables: Any) -> dt.timezone:
        tz_str = None
        if expr is not None and expr.extras:
            tz_str = expr.extras.get("time_zone")
        if tz_str is None:
            tz_str = variables.get("time_zone")
        if tz_str is None:
            return dt.timezone.utc
        try:
            hours = int(tz_str.replace(":", "")[:3])
            return dt.timezone(dt.timedelta(hours=hours))
        except ValueError:
            return dt.timezone.utc

    def _normalize_value(self, value: Any) -> Any:
        if isinstance(value, (list, tuple, set)):
            return [self._normalize_value(v) for v in value]
        if isinstance(value, str):
            try:
                dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=dt.timezone.utc)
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
        case_insensitive = expr.extras.get("case_insensitive", False) if expr.extras else False

        def make_comparator(op: str, val: Any) -> Callable[[Dict[str, Any]], bool]:
            if isinstance(val, dt.datetime):
                def dt_comparator(data: Dict[str, Any]) -> bool:
                    x = self._get_nested_value(data, expr.key)
                    x_dt = self._normalize_value(x)
                    if not isinstance(x_dt, dt.datetime):
                        return False
                    if x_dt.tzinfo is None:
                        x_dt = x_dt.replace(tzinfo=dt.timezone.utc)
                    if val.tzinfo is None:
                        val_tz = val.replace(tzinfo=dt.timezone.utc)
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
            elif op == "range":
                if not (isinstance(val, list) and len(val) == 2):
                    raise ValueError("range requires [start, end]")
                return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), (int, float)) and val[
                    0] <= x <= val[1]
            elif op == "wildcard":
                pattern = re.escape(str(val)).replace(r'\*', '.*').replace(r'\?', '.')
                pattern = f"^{pattern}$"
                return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), str) and bool(
                    re.match(pattern, x, re.IGNORECASE if case_insensitive else 0))
            elif op == "prefix":
                return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), str) and (
                    x.startswith(str(val)) if not case_insensitive else x.lower().startswith(str(val).lower()))
            elif op == "re":
                return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), str) and bool(
                    re.match(str(val), x, re.IGNORECASE if case_insensitive else 0))
            elif op in ("eq", "neq"):
                if case_insensitive and isinstance(val, str):
                    return lambda data: isinstance((x := self._get_nested_value(data, expr.key)), str) and (
                        x.lower() == val.lower() if op == "eq" else x.lower() != val.lower())
                return lambda data: self._get_nested_value(data,
                                                           expr.key) == val if op == "eq" else self._get_nested_value(
                    data, expr.key) != val  # 修复 x 引用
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
        """
        用途: 将单一表达式转换为 Elasticsearch DSL 字符串。
        """
        value = self._resolve_value(expr.value, expr, **variables)
        if isinstance(value, dt.datetime):
            value = value.isoformat()
        elif isinstance(value, list):
            value = [v.isoformat() if isinstance(v, dt.datetime) else v for v in value]

        query = {}
        time_zone = self._get_timezone(expr, **variables).utcoffset(dt.datetime.now()).total_seconds() / 3600
        time_zone_str = f"{'+' if time_zone >= 0 else '-'}{abs(int(time_zone)):02d}:00"

        if expr.operator == "eq":
            query = {"term": {expr.key: {"value": value, "case_insensitive": expr.extras.get("case_insensitive",
                                                                                             False) if expr.extras else False}}}
        elif expr.operator == "neq":
            query = {"bool": {"must_not": {"term": {expr.key: {"value": value,
                                                               "case_insensitive": expr.extras.get("case_insensitive",
                                                                                                   False) if expr.extras else False}}}}}
        elif expr.operator in ("gt", "gte", "lt", "lte"):
            query = {"range": {expr.key: {expr.operator: value, "time_zone": time_zone_str}}}
        elif expr.operator == "range":
            if not isinstance(value, list) or len(value) == 2:
                raise ValueError("range requires [start, end]")
            query = {"range": {expr.key: {"gte": value[0], "lte": value[1], "time_zone": time_zone_str}}}
        elif expr.operator == "wildcard":
            query = {"wildcard": {expr.key: {"value": value, "case_insensitive": expr.extras.get("case_insensitive",
                                                                                                 False) if expr.extras else False}}}
        elif expr.operator == "prefix":
            query = {"prefix": {expr.key: {"value": value, "case_insensitive": expr.extras.get("case_insensitive",
                                                                                               False) if expr.extras else False}}}
        elif expr.operator == "re":
            query = {"regexp": {expr.key: {"value": value, "case_insensitive": expr.extras.get("case_insensitive",
                                                                                               False) if expr.extras else False}}}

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
#             print(f"Python Comparator: {python_comp}")
#             es_dsl = expr.transform("es")
#             print(f"ES DSL: {es_dsl}")
#         except Exception as e:
#             print(f"Transform Error: {e}")
#
#     print("\n=== Testing Requirement 2: Match Expressions (matched_each) ===\n")
#     test_data_dict = data_dicts[0]
#     test_data_doc = data_docs[0]
#     print(f"Testing data: {test_data_dict}")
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
#
#     expr = Expression("age_filter", "age", "gt", 18, {})
#     python_comp = expr.transform("python", date_ref="2025-01-01")
#     print(python_comp)
#
#     data = {"name": "Alice", "age": 25, "gender": "女"}
#     result = expr.matched("python", data)
#     doc = SimpleUser(**data)
#     es_result = expr.matched("es", doc)
#     print(result)
#     print(es_result)
#
#     # 单表达式
#     result = expr.matched_each("python", data)
#     print(result)
#     # 多表达式
#     exprs = [
#         Expression("age_filter", "age", "gt", 18, {}),
#         Expression("gender_filter", "gender", "eq", "女", {"case_insensitive": True})
#     ]
#     all_results = expr.matched_each("python", data, exprs=exprs)
#     print(all_results)
#
#     dataset = [{"name": "Alice", "age": 25}, {"name": "Bob", "age": 17}]
#     filtered = list(expr.filter("python", dataset))
#     docs = [SimpleUser(**d) for d in dataset]
#     es_filtered = list(expr.filter("es", docs))
#
#     print(filtered)
#     print(es_filtered)
#     for user in es_filtered:
#         print(f"Name: {user.name}, Age: {user.age}")
#
# if __name__ == "__main__":
#     run_tests()

expr = Expression("age_filter", "age", "gt", 18, {})
dataset = [{"name": "Alice", "age": 25}, {"name": "Bob", "age": 20}]
filtered = list(expr.filter("python", dataset))  # 打印[{'name': 'Alice', 'age': 25}]
docs = [SimpleUser(**d) for d in dataset]  # 打印 [SimpleUser()]
# es_filtered = list(expr.filter("es", docs))

print(filtered)
# print(es_filtered)

for user in expr.filter("es", docs):
    print(f"Name: {user.name}, Age: {user.age}")  # 获取SimpleUSer字段：Name: Alice, Age: 25


es_matched = expr.matched("es", docs[0])
print(es_matched)
