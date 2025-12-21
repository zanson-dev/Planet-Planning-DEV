class SchemaDAO:
    def __init__(self, db):
        self.db = db

    def list_tables(self, include_internal: bool = False):
        """
        Return a list of table names in the current SQLite database.
        Set include_internal to True to include SQLite's internal tables.
        """
        sql = """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
        """

        params = ()

        if not include_internal:
            sql += " AND name NOT LIKE 'sqlite_%'"

        sql += " ORDER BY name"

        rows = self.db.execute(sql, params).fetchall()

        tables = []
        for row in rows:
            try:
                tables.append(row["name"])
            except Exception:
                tables.append(row[0])

        return tables
