import dataclasses
import re
from typing import Any, Dict, Iterator, List, Literal, Optional

import datetime as dt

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
        from explib4.adapter import adapter_factory

        adapter_instance = adapter_factory(adapter)
        return adapter_instance.transform(self, **variables)

    def matched(self, adapter: AdapterType, data: Any, **variables: Any) -> bool:
        from explib4.adapter import adapter_factory

        adapter_instance = adapter_factory(adapter)
        return adapter_instance.matched(self, data, **variables)

    @classmethod
    def matched_each(cls, adapter: AdapterType, exprs: List['Expression'], data: Any, **variables: Any) -> Dict[
        str, bool]:
        from explib4.adapter import adapter_factory

        adapter_instance = adapter_factory(adapter)
        return adapter_instance.matched_each(exprs, data, **variables)

    def filter(self, adapter: AdapterType, dataset: Any, **variables: Any) -> Iterator[Any]:
        """
        用途: 从数据集中过滤满足表达式的数据。
        作用: 提供统一的数据过滤接口。
        """
        from explib4.adapter import adapter_factory

        adapter_instance = adapter_factory(adapter)
        return adapter_instance.filter(self, dataset, **variables)

    def filter(self, adapter: AdapterType, dataset: Any, **variables: Any) -> Iterator[Any]:
        """
        用途: 从数据集中过滤满足表达式的数据。
        作用: 提供统一的数据过滤接口。
        """
        from explib4.adapter import adapter_factory

        adapter_instance = adapter_factory(adapter)
        return adapter_instance.filter(self, dataset, **variables)
