from dao.schema_dao import SchemaDAO


class SchemaService:
    def __init__(self, db):
        self.dao = SchemaDAO(db)

    def list_tables(self, include_internal: bool = False):
        """Expose table listing for views/controllers."""
        return self.dao.list_tables(include_internal)
