# 测试脚本
from elasticsearch_dsl import Keyword

from explib4.simpleORM import SimpleDocument
from explib4.expression import Expression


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
    print("=== Testing matched_each ===")
    data_dicts = {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": "北京",
                  "create_time": "2024-12-30T03:03:15.889827"}

    # 转化为 SimpleUser 对象
    data_simple_document = SimpleUser(**data_dicts)

    eq_expr = Expression("eq_filter", "name", "eq", ["Alice", "Bob"])
    print(eq_expr.transform("python"))
    print(eq_expr.transform("es"))

    # 测试neq  --> 转换为must_not
    neq_expr = Expression("eq_filter", "name", "neq", ["Alice", "Bob"])
    print(neq_expr.transform("python"))
    print(neq_expr.transform("es"))

    # 测试re
    expr_re = Expression("re_filter", "name", "re", "^A.*", {"case_insensitive": True})
    print(expr_re.transform("python"))
    print(expr_re.transform("es"))

    # 测试prefix
    expr_prefix = Expression("prefix_filter", "name", "prefix", "A", {"case_insensitive": True})
    print(expr_prefix.transform("python"))
    print(expr_prefix.transform("es"))

    # 测试wildcard
    expr_wildcard = Expression("wildcard_filter", "name", "wildcard", "A", {"case_insensitive": "true"})
    print(expr_wildcard.transform("python"))
    print(expr_wildcard.transform("es"))

    # 测试lt
    expr_lt = Expression("lt_filter", "age", "lt", 30)
    print(expr_lt.transform("python"))
    print(expr_lt.transform("es"))

    expr_lt_time = Expression("lt_filter", "create_time", "lt", "2024-12-30T03:03:15.889827")
    print(expr_lt_time.transform("python"))
    print(expr_lt_time.transform("es"))

    # 测试gte
    expr_gte = Expression("gte_filter", "age", "gte", 18)
    print(expr_gte.transform("python"))
    print(expr_gte.transform("es"))

    # 测试 range
    expr_range = Expression("range_filter", "age", "range", "[18,30]")
    print(expr_range.transform("python"))
    print(expr_range.transform("es"))

    # 测试 es 时间范围
    expr_range_date_es = Expression("range_filter", "create_time", "range", "[now-7d,now]")
    print(expr_range_date_es.transform("python"))
    print(expr_range_date_es.transform("es"))

    # 测试时间范围 正常时间和es时间混合
    expr_range_date = Expression("range_filter", "create_time", "range", "[2025-06-01,now]")
    print(expr_range_date.transform("python"))
    print(expr_range_date.transform("es"))

    # 测试闭区间
    expr_range_date_close = Expression("range_filter", "age", "range", "(100,999)")
    print(expr_range_date_close.transform("python"))
    print(expr_range_date_close.transform("es"))

    # 测试matched
    print(eq_expr.matched("python", data_dicts))
    print(eq_expr.matched("es", data_simple_document))

    # 测试matched_each
    expr_list = [
        Expression("age_filter", "age", "gt", 18),
        Expression("gender_filter", "gender", "eq", ["女"], {"case_insensitive": True}),
        Expression("city_filter", "city", "eq", ["北京"]),
        Expression("range_filter", "age", "range", "[18,30]")
    ]
    print(Expression.matched_each("python", expr_list, data_dicts))
    print(Expression.matched_each("es", expr_list, data_simple_document))

    # 测试filter
    data_lists = [
        {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": "北京"},
        {"name": "Bob", "email": "bob@example.com", "age": 30, "gender": "男", "city": "上海"},
        {"name": "Charlie", "email": "charlie@example.com", "age": 40, "gender": "男", "city": "广州"}
    ]

    # expr = Expression("age_filter", "age", "gt", 25)
    expr = Expression("range_filter", "age", "range", "[26,30]")
    filtered = expr.filter("python", data_lists)
    for user in filtered:
        print(user)
    print(list(expr.filter("python", data_lists)))
    docs = [SimpleUser(**d) for d in data_lists]

    for user in expr.filter("es", docs):
        print(user.to_dict())
    print(list(expr.filter("es", docs)))

    # 嵌套数据
    data_dicts_nested = {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女",
                         "city": {"name": "北京"}}
    nested_expr = Expression("city_filter", "city.name", "eq", ["北京"])
    py_tran = nested_expr.transform("python")
    es_tran = nested_expr.transform("es")
    print(py_tran)
    print(es_tran)
    print(nested_expr.matched("python", data_dicts_nested))
    print(nested_expr.matched("es", SimpleUser(**data_dicts_nested)))

    # 嵌套数据matched_each
    expr_list_nested = [
        Expression("age_filter", "age", "gt", 18),
        Expression("gender_filter", "gender", "eq", ["女"], {"case_insensitive": True}),
        Expression("city_filter", "city.name", "eq", ["北京"]),
        Expression("range_filter", "age", "range", "[18,30]")
    ]
    print(Expression.matched_each("python", expr_list_nested, data_dicts_nested))
    print(Expression.matched_each("es", expr_list_nested, SimpleUser(**data_dicts_nested)))

    # 测试filter
    data_lists_nested = [
        {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": {"name": "北京"}},
        {"name": "Bob", "email": "bob@example.com", "age": 30, "gender": "男", "city": {"name": "上海"}},
        {"name": "Charlie", "email": "charlie@example.com", "age": 40, "gender": "男", "city": {"name": "广州"}}
    ]
    filtered_nested = nested_expr.filter("python", data_lists_nested)
    for user in filtered_nested:
        print(user)

    filtered_nested_es = nested_expr.filter("es", [SimpleUser(**d) for d in data_lists_nested])
    for user in filtered_nested_es:
        print(user.to_dict())


if __name__ == "__main__":
    run_tests()
