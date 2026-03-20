class ClientListDAO:
    def __init__(self, db):
        self.db = db

    def all(self):
        return self.db.execute(
            "SELECT * FROM clientlist ORDER BY fullname COLLATE NOCASE"
        ).fetchall()

    def get(self, client_id):
        return self.db.execute(
            "SELECT * FROM clientlist WHERE client_id=?", (client_id,)
        ).fetchone()

    def create(
        self,
        fullname,
        email_address,
        address=None,
        company_id=None,
        phone_number=None,
        status=None,
        client_type=None,
        company_name=None,
        company_status=None,
        area_id=None,
        contact_name=None,
        contact_email=None,
        contact_phone=None,
        notes=None,
        create_date=None,
    ):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO clientlist (
                fullname,
                email_address,
                address,
                company_id,
                phone_number,
                status,
                client_type,
                company_name,
                company_status,
                area_id,
                contact_name,
                contact_email,
                contact_phone,
                notes,
                create_date
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, COALESCE(?, CURRENT_TIMESTAMP)
            )
            """,
            (
                fullname,
                email_address,
                address,
                company_id,
                phone_number,
                status,
                client_type,
                company_name,
                company_status,
                area_id,
                contact_name,
                contact_email,
                contact_phone,
                notes,
                create_date,
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update(
        self,
        client_id,
        fullname,
        email_address,
        address=None,
        company_id=None,
        phone_number=None,
        status=None,
        client_type=None,
        company_name=None,
        company_status=None,
        area_id=None,
        contact_name=None,
        contact_email=None,
        contact_phone=None,
        notes=None,
    ):
        self.db.execute(
            """
            UPDATE clientlist
               SET fullname=?,
                   email_address=?,
                   address=?,
                   company_id=?,
                   phone_number=?,
                   status=?,
                   client_type=?,
                   company_name=?,
                   company_status=?,
                   area_id=?,
                   contact_name=?,
                   contact_email=?,
                   contact_phone=?,
                   notes=?
             WHERE client_id=?
            """,
            (
                fullname,
                email_address,
                address,
                company_id,
                phone_number,
                status,
                client_type,
                company_name,
                company_status,
                area_id,
                contact_name,
                contact_email,
                contact_phone,
                notes,
                client_id,
            ),
        )
        self.db.commit()

    def delete(self, client_id):
        self.db.execute("DELETE FROM clientlist WHERE client_id=?", (client_id,))
        self.db.commit()
