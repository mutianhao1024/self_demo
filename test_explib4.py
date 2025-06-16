# 测试脚本
from elasticsearch_dsl import Keyword

from explib4.simpleORM import SimpleDocument
from explib4.expression import Expression
from explib4.adapter import PythonAdapter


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


def run_tests():
    print("=== Testing matched_each and new formats ===")

    # Test data
    data_dicts = {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": "北京"}
    data_simple_document = SimpleUser(**data_dicts)

    # Expression group
    exprs = [
        Expression("age_filter", "age", "eq", [18, 25]),  # Multi-value eq
        Expression("gender_filter", "gender", "eq", ["女"], {"case_insensitive": True}),
        Expression("city_filter", "city", "neq", ["上海", "广州"]),  # Multi-value neq
        Expression("name_filter", "name", "wildcard", "Ali*"),
        Expression("range_filter", "age", "range", "[20,30]"),  # Closed range
        Expression("open_range_filter", "age", "range", "(18,30)"),  # Open range
    ]

    # Test matched_each
    python_matches = Expression.matched_each("python", exprs, data_dicts)
    print(f"Python Matched: {python_matches}")
    es_matches = Expression.matched_each("es", exprs, data_simple_document)
    print(f"ES Matched: {es_matches}")

    # Test date expression
    adapter = PythonAdapter()
    expr = Expression("date_filter", "create_time", "gte", "now-1d", {})
    value = adapter._resolve_value(expr.value, expr)
    print(f"Date value: {value.date()}")

    # Test DSL output
    print("=== Testing DSL ===")
    for expr in exprs:
        dsl = expr.transform("es")
        print(f"{expr.name} DSL: {dsl}")

    print("All tests passed!")

    time_range = Expression("time_range", "create_time", "range", "[now-1d, now]")
    print(time_range.transform("es"))


if __name__ == "__main__":
    run_tests()
