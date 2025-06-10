import dataclasses
import re
from typing import Any, Callable, Dict, Iterator, List, Literal, Optional, Tuple, Union
from datetime import datetime, timezone
import json
from abc import ABC, abstractmethod
import datetime as dt
from es_date_math_parser import ESDateMathParser


OPERATORS = ["eq", "neq", "lt", "lte", "gt", "gte", "range", "wildcard", "re", "prefix"]
LOGICAL_OPERATORS = ["and", "or"]
AdapterType = Literal["es", "python"]


@dataclasses.dataclass
class Expression:
    name: str
    key: str
    operator: str
    value: Any
    extras: Optional[Dict[str, Any]] = None  # 附加参数（如 {"case_insensitive": True}），控制比较行为。
    _sub_expressions: Optional[List[Tuple[str, 'Expression']]] = None  # 私有字段，存储逻辑拼接的子表达式（如 AND 或 OR 的子表达式）
    _is_negated: bool = False  # 私有字段，标记表达式是否被取反（通过 NOT 操作）。

    def __post_init__(self):
        """
        用途: dataclass 自动调用的初始化后处理方法，用于验证和规范化字段值。
        作用: 确保表达式定义合法，避免无效配置。
        """
        if self._sub_expressions:
            # 用途: 检查复合表达式（有 _sub_expressions）时，operator 必须是逻辑运算符（如 "and" 或 "or"）。
            # 作用: 防止复合表达式使用非逻辑运算符（如 "eq"），确保逻辑拼接的正确性。
            if self.operator not in LOGICAL_OPERATORS:
                raise ValueError(f"Composite expression must use logical operator, got: {self.operator}")
        else:
            if self.operator not in OPERATORS:
                # 用途: 对于非复合表达式，验证 operator 是否在支持的基本运算符列表 OPERATORS 中（如 ["eq", "neq", "lt", ...]）。
                # 作用: 确保单个表达式的运算符合法。
                raise ValueError(f"Unsupported operator: {self.operator}")
        if not self.name or (not self.key and not self._sub_expressions):
            # 用途: 验证 name 非空，且 key 或 _sub_expressions 至少有一个非空。
            # 作用: 保证表达式有唯一标识（name）和有效的比较字段（key）或子表达式。
            raise ValueError("name and key (or sub_expressions) cannot be empty")
        self.extras = self.extras or {}  # 如果 extras 为 None，初始化为空字典。

    def __and__(self, other: 'Expression') -> 'Expression':
        """
        用途: 定义 & 运算符的重载，用于逻辑与（AND）拼接两个表达式。
        作用: 允许通过 expr1 & expr2 创建复合表达式。
        """
        return Expression(
            name=f"{self.name}_and_{other.name}",
            key="",
            operator="and",
            value=None,
            _sub_expressions=[
                ("and", self),
                ("and", other)
            ]
        )

    def __or__(self, other: 'Expression') -> 'Expression':
        """
        用途: 定义 | 运算符的重载，用于逻辑或（OR）拼接两个表达式。
        作用: 允许通过 expr1 | expr2 创建复合表达式。
        """
        return Expression(
            name=f"{self.name}_or_{other.name}",
            key="",
            operator="or",
            value=None,
            _sub_expressions=[
                ("or", self),
                ("or", other)
            ]
        )

    def __invert__(self) -> 'Expression':
        """
        用途: 定义 ~ 运算符的重载，用于逻辑非（NOT）反转表达式。
        作用: 允许通过 ~expr 创建取反表达式。
        """
        return Expression(
            name=f"not_{self.name}",
            key=self.key,
            operator=self.operator,
            value=self.value,
            extras=self.extras,
            _sub_expressions=self._sub_expressions,
            _is_negated=not self._is_negated
        )

    def transform(self, adapter: AdapterType, **variables: Any) -> Any:
        """
        用途: 将表达式转换为目标适配器（如 python 或 es）的对象。
        作用: 提供统一的转换接口，委托给具体适配器。
        """
        adapter_instance = adapter_factory(adapter)
        return adapter_instance.transform(self, **variables)

    def matched(self, adapter: AdapterType, data: Any, **variables: Any) -> bool:
        """
        用途: 调用适配器的 matched 方法，传入表达式和数据。
        作用: 返回布尔值，表示数据是否匹配表达式。
        """
        adapter_instance = adapter_factory(adapter)
        return adapter_instance.matched(self, data, **variables)

    def matched_each(self, adapter: AdapterType, data: Any, **variables: Any) -> Dict[str, bool]:
        """
        用途: 调用适配器的 matched_each 方法。
        作用: 返回 {name: bool} 字典，记录每个子表达式的匹配结果。
        """
        adapter_instance = adapter_factory(adapter)
        return adapter_instance.matched_each(self, data, **variables)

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
    def matched_each(self, expr: Expression, data: Any, **variables: Any) -> Dict[str, bool]:
        pass

    @abstractmethod
    def filter(self, expr: Expression, dataset: Any, **variables: Any) -> Iterator[Any]:
        pass

    def _resolve_value(self, value: Any, **variables: Any) -> Any:
        """
        用途: 解析表达式的 value，支持变量替换和时间表达式。
        作用: 将 value 转换为实际值（如替换 {{var}} 或解析 now+1h）。
        """
        if isinstance(value, str) and value.startswith("{{") and value.endswith("}}"):
            # 处理变量格式（如 {{username}}），从 **variables 中提取对应值。
            var_name = value[2:-2]
            if var_name not in variables:
                raise ValueError(f"Variable {var_name} not provided")
            return variables[var_name]
        elif isinstance(value, str):
            # 仅尝试解析日期表达式或 ISO 8601 格式
            if value.startswith("now") or re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", value):
                try:
                    parser = ESDateMathParser()
                    tz = self._get_timezone(**variables)
                    return parser.parse(value, timezone=tz)
                except ValueError:
                    return value  # 非日期格式的字符串作为字面值
            return value  # 其他字符串（如 imp* 或 Alice）作为字面值
        return value

    def _get_timezone(self, **variables: Any) -> Optional[dt.timezone]:
        tz_str = variables.get("time_zone", "+08:00")
        try:
            hours = int(tz_str.replace(":", "")[:3])  # e.g., +08:00 -> +0800
            return dt.timezone(dt.timedelta(hours=hours))
        except ValueError:
            return dt.timezone.utc

    def _get_nested_value(self, data: Dict[str, Any], key: str) -> Any:
        """
        用途: 从嵌套数据中提取字段值，支持 foo.bar 格式。
        作用: 处理复杂 JSON 结构的数据访问。
        """
        keys = key.split(".")
        current = data
        for k in keys:
            if isinstance(current, list):
                return [self._get_nested_value(item, ".".join(keys[keys.index(k):])) for item in current]
            if not isinstance(current, dict) or k not in current:
                return None
            current = current[k]
        return current

    def _normalize_value(self, value: Any) -> Any:
        """
        用途: 规范化值类型，确保比较时类型一致。
        作用: 处理 Python 中缺少隐式类型转换的问题。
        """
        if isinstance(value, (list, tuple, set)):
            return [self._normalize_value(v) for v in value]
        if isinstance(value, str):
            try:
                # 确保解析为带时区的 datetime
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

class PythonAdapter(Adapter):
    """
    用途: 实现 Adapter 接口，针对 Python 环境将表达式转换为可执行的 Callable。
    """

    def transform(self, expr: Expression, **variables: Any) -> Callable[[Any], bool]:
        """
        用途: 将表达式转换为返回布尔值的 Python 函数。
        作用: 生成可用于 matched 和 filter 的比较函数。
        """
        if expr._sub_expressions:
            sub_comparators = [
                (logic_op, self.transform(sub_expr, **variables), sub_expr)
                for logic_op, sub_expr in expr._sub_expressions
            ]

            def comparator(data: Any) -> bool:
                """
                用途: 处理复合表达式，递归转换子表达式为比较函数。
                作用: 为每个子表达式生成 (logic_op, comparator, sub_expr) 元组，保留子表达式的上下文。
                """
                results = [comp(self._get_nested_value(data, sub_expr.key)) for _, comp, sub_expr in sub_comparators]
                if sub_comparators[0][0] == "and":
                    result = all(results)
                else:
                    result = any(results)
                return not result if expr._is_negated else result

            return comparator

        value = self._resolve_value(expr.value, **variables)
        value = self._normalize_value(value)
        case_insensitive = expr.extras.get("case_insensitive", False)

        def make_comparator(op: str, val: Any) -> Callable[[Any], bool]:
            """
            用途: 根据运算符和值生成具体的比较函数。
            作用: 为每个支持的运算符（eq, gt, wildcard, 等）定义匹配逻辑。
            """
            if isinstance(val, datetime):
                def dt_comparator(x: Any) -> bool:
                    x_dt = self._normalize_value(x)
                    if not isinstance(x_dt, datetime):
                        return False
                    # 确保比较时双方都有时区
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
            elif op == "range":
                if not (isinstance(val, list) and len(val) == 2):
                    raise ValueError("range requires [start, end]")
                return lambda x: isinstance(x, (int, float)) and val[0] <= x <= val[1]
            elif op == "wildcard":
                pattern = re.escape(str(val)).replace(r'\*', '.*').replace(r'\?', '.')
                pattern = f"^{pattern}$"
                return lambda x: isinstance(x, str) and bool(
                    re.match(pattern, x, re.IGNORECASE if case_insensitive else 0))
            elif op == "prefix":
                return lambda x: isinstance(x, str) and x.startswith(
                    str(val)) if not case_insensitive else x.lower().startswith(str(val).lower())
            elif op == "re":
                return lambda x: isinstance(x, str) and bool(
                    re.match(str(val), x, re.IGNORECASE if case_insensitive else 0))
            elif op in ("eq", "neq"):
                if case_insensitive and isinstance(val, str):
                    return lambda x: isinstance(x, str) and (
                        x.lower() == val.lower() if op == "eq" else x.lower() != val.lower())
                return lambda x: x == val if op == "eq" else x != val
            elif op in ("gt", "gte", "lt", "lte"):
                return lambda x: isinstance(x, (int, float)) and (
                        (op == "gt" and x > val) or
                        (op == "gte" and x >= val) or
                        (op == "lt" and x < val) or
                        (op == "lte" and x <= val)
                )
            return lambda x: False

        return make_comparator(expr.operator, value)

    def matched(self, expr: Expression, data: Any, **variables: Any) -> bool:
        """
        用途: 判断单条数据是否匹配表达式：
            生成比较函数（comparator）。
            提取字段值（expr.key），或对复合表达式使用整个数据。
            应用比较函数，返回布尔结果。
        作用: 实现单条记录的匹配逻辑。
        """
        comparator = self.transform(expr, **variables)
        value = self._get_nested_value(data, expr.key) if not expr._sub_expressions else data
        return comparator(value)

    def matched_each(self, expr: Expression, data: Any, **variables: Any) -> Dict[str, bool]:
        """
        用途: 返回子表达式的匹配结果字典：
            递归处理复合表达式的子表达式。
            对于单一表达式，记录其名称和匹配结果。
        作用: 提供子表达式的详细匹配信息，用于调试或分析。
        """
        results = {}
        if expr._sub_expressions:
            for _, sub_expr in expr._sub_expressions:
                results.update(self.matched_each(sub_expr, data, **variables))
        else:
            results[expr.name] = self.matched(expr, data, **variables)
        return results

    def filter(self, expr: Expression, dataset: Any, **variables: Any) -> Iterator[Any]:
        """
        用途: 从数据集中过滤匹配的记录：
            遍历数据集，逐条调用 matched。
            产生（yield）满足条件的记录。
        作用: 实现数据集筛选功能。
        """
        for item in dataset:
            if self.matched(expr, item, **variables):
                yield item


class ElasticsearchAdapter(Adapter):
    """
    用途: 实现 Adapter 接口，针对 Elasticsearch 平台生成 DSL 查询。
    作用: 将表达式转换为可用于 Elasticsearch 的 JSON 查询字符串。
    """

    def transform(self, expr: Expression, **variables: Any) -> str:
        """
        用途: 将表达式转换为 Elasticsearch DSL 字符串。
        作用: 生成符合 Elasticsearch 查询格式的 JSON 字符串（如 {"query": {...}}）。
        """
        if expr._sub_expressions:
            bool_query = {"bool": {}}
            if expr.operator == "and":
                bool_query["bool"]["must"] = []
            else:
                bool_query["bool"]["should"] = []
            for _, sub_expr in expr._sub_expressions:
                sub_query = json.loads(self.transform(sub_expr, **variables))["query"]
                bool_query["bool"]["must" if expr.operator == "and" else "should"].append(sub_query)
            if expr._is_negated:
                bool_query = {"bool": {"must_not": bool_query}}
            return json.dumps({"query": bool_query})

        value = self._resolve_value(expr.value, **variables)
        # 将 datetime 转换为 ISO 8601 字符串
        if isinstance(value, datetime):
            value = value.isoformat()
        elif isinstance(value, list):
            value = [v.isoformat() if isinstance(v, datetime) else v for v in value]
        query = {}
        if expr.operator == "eq":
            query = {
                "term": {expr.key: {"value": value, "case_insensitive": expr.extras.get("case_insensitive", False)}}}
        elif expr.operator == "neq":
            query = {"bool": {"must_not": {
                "term": {expr.key: {"value": value, "case_insensitive": expr.extras.get("case_insensitive", False)}}}}}
        elif expr.operator in ("gt", "gte", "lt", "lte"):
            query = {"range": {expr.key: {expr.operator: value, "time_zone": expr.extras.get("time_zone", "+08:00")}}}
        elif expr.operator == "range":
            if not (isinstance(value, list) and len(value) == 2):
                raise ValueError("range requires [start, end]")
            query = {"range": {
                expr.key: {"gte": value[0], "lte": value[1], "time_zone": expr.extras.get("time_zone", "+08:00")}}}
        elif expr.operator == "wildcard":
            query = {"wildcard": {
                expr.key: {"value": value, "case_insensitive": expr.extras.get("case_insensitive", False)}}}
        elif expr.operator == "prefix":
            query = {
                "prefix": {expr.key: {"value": value, "case_insensitive": expr.extras.get("case_insensitive", False)}}}
        elif expr.operator == "re":
            query = {
                "regexp": {expr.key: {"value": value, "case_insensitive": expr.extras.get("case_insensitive", False)}}}
        if expr._is_negated:
            query = {"bool": {"must_not": query}}
        return json.dumps({"query": query})

    def matched(self, expr: Expression, data: Any, **variables: Any) -> bool:
        """
        用途: 复用 PythonAdapter 的匹配逻辑。
        作用: 模拟 Elasticsearch 查询的本地执行（未连接实际数据库）。
        后续调用已经定义好的查询
        """
        python_adapter = PythonAdapter()
        return python_adapter.matched(expr, data, **variables)

    def matched_each(self, expr: Expression, data: Any, **variables: Any) -> Dict[str, bool]:
        """
        用途: 复用 PythonAdapter 的子表达式匹配逻辑。
        作用: 返回子表达式的匹配结果字典。
        """
        python_adapter = PythonAdapter()
        return python_adapter.matched_each(expr, data, **variables)

    def filter(self, expr: Expression, dataset: Any, **variables: Any) -> Iterator[Any]:
        """
        用途: 复用 PythonAdapter 的过滤逻辑。
        作用: 模拟本地数据集的过滤。
        """
        python_adapter = PythonAdapter()
        return python_adapter.filter(expr, dataset, **variables)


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
def run_tests():
    data = [
        {"user.name": "Alice", "age": 30, "created_at": "2025-06-04T19:20:00", "tag": "important"},
        {"user.name": "Bob", "age": 20, "created_at": "2025-06-04T18:00:00", "tag": "normal"},
        {"user.name": "Charlie", "age": 35, "created_at": "2025-06-04T19:45:00", "tag": "filtered"},
        {"user.name": "David", "age": 25, "created_at": "2025-06-04T19:15:00", "tag": "test"}
    ]

    tests = [
        ("eq_test", "user.name", "eq", "Alice", {"case_insensitive": True}),
        ("neq_test", "user.name", "neq", "Bob", {}),
        ("lt_test", "age", "lt", 25, {}),
        ("lte_test", "age", "lte", 25, {}),
        ("gt_test", "age", "gt", 25, {}),
        ("gte_test", "age", "gte", 25, {}),
        ("wildcard_test", "tag", "wildcard", "fi*t", {"case_insensitive": True}),
        ("prefix_test", "tag", "prefix", "filter", {}),
        ("regex_test", "user.name", "re", "^[A-C].*", {"case_insensitive": True}),
        ("range_test", "age", "range", [20, 30], {}),
        ("time_filter", "created_at", "lt", "2025-06-04T19:30:00", {"time_zone": "+08:00"}),
        ("time_range_test", "created_at", "range", ["2025-06-04T19:00:00", "2025-06-04T19:30:00"],
         {"time_zone": "+08:00"}),
        ("var_test", "user.name", "eq", "{{username}}", {}),
        ("date_math_test", "created_at", "gte", "now-1y", {"time_zone": "+08:00"}),
    ]

    print("=== Testing Expression for all operators ===\n")

    for name, key, op, value, extras in tests:
        print(f"\nTesting operator: {op} ({name})")
        expr = Expression(name=name, key=key, operator=op, value=value, extras=extras)

        try:
            variables = {"username": "Alice"} if name == "var_test" else {}
            comp = expr.transform("python", **variables)
            print("Python Comparator Results:")
            for item in data:
                result = comp(item)
                print(f"  {item[key]} -> {result}")
        except Exception as e:
            print(f"Python Transform Error: {e}")

        try:
            es_dsl = expr.transform("es", **variables)
            print(f"ES DSL Output: {es_dsl}")
        except Exception as e:
            print(f"ES DSL Error: {e}")

        try:
            print("Matched Results:")
            for item in data:
                result = expr.matched("python", item, **variables)
                print(f"  {item[key]} -> {result}")
        except Exception as e:
            print(f"Matched Error: {e}")

        try:
            results = list(expr.filter("python", data, **variables))
            print("Filter Results:")
            print(f"  {results}")
        except Exception as e:
            print(f"Filter Error: {e}")

    print("\n=== Testing Logical Operations ===\n")
    expr1 = Expression("age_filter", "age", "gte", 25, {})
    expr2 = Expression("tag_filter", "tag", "wildcard", "fi*t*", {"case_insensitive": True})
    expr_and = expr1 & expr2
    expr_or = expr1 | expr2
    expr_not = ~expr1

    print("Testing AND:")
    try:
        print(f"Match Each: {expr_and.matched_each('python', data[0])}")
        print(f"Filter: {list(expr_and.filter('python', data))}")
        print(f"ES DSL: {expr_and.transform('es')}")
    except Exception as e:
        print(f"AND Error: {e}")

    print("\nTesting OR:")
    try:
        print(f"Match Each: {expr_or.matched_each('python', data[0])}")
        print(f"Filter: {list(expr_or.filter('python', data))}")
        print(f"ES DSL: {expr_or.transform('es')}")
    except Exception as e:
        print(f"OR Error: {e}")

    print("\nTesting NOT:")
    try:
        print(f"Match Each: {expr_not.matched_each('python', data[0])}")
        print(f"Filter: {list(expr_not.filter('python', data))}")
        print(f"ES DSL: {expr_not.transform('es')}")
    except Exception as e:
        print(f"NOT Error: {e}")


if __name__ == "__main__":
    run_tests()
