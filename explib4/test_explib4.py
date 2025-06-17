# 测试脚本
from elasticsearch_dsl import Keyword

from explib4.simpleORM import SimpleDocument
from explib4.expression import Expression
from explib4.adapter import PythonAdapter, ElasticsearchAdapter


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
    data_dicts = {"name": "Alice", "email": "alice@example.com", "age": 25, "gender": "女", "city": "北京",
                  "create_time": "2024-12-30T03:03:15.889827"}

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
    # 测试eq
    eq_expr = Expression("eq_filter", "name", "eq", ["Alice", "Bob"])
    print(eq_expr.transform("python"))
    print(eq_expr.transform("es"))

    # 测试neq  --> 转换为must_not
    neq_expr = Expression("eq_filter", "name", "neq", ["Alice", "Bob"])
    print(neq_expr.transform("python"))
    print(neq_expr.transform("es"))

    # 测试re
    expr_re = Expression("re_filter", "name", "re", "^A.*",{"case_insensitive": True})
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
