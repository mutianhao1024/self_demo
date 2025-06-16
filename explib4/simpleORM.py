from elasticsearch_dsl import Document, Keyword, Date, Object


class SimpleDocument(Document):
    create_user = Keyword(required=True)
    create_time = Date(required=True)
    probi_op = Object(required=True, properties={
        'op_time': Date(required=True)
    })


