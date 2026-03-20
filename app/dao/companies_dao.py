class CompaniesDAO:
    def __init__(self, db):
        self.db = db

    def all(self):
        return self.db.execute(
            "SELECT * FROM companies ORDER BY company_name COLLATE NOCASE"
        ).fetchall()

    def get(self, company_id):
        return self.db.execute(
            "SELECT * FROM companies WHERE company_id=?",
            (company_id,),
        ).fetchone()

    def create(
        self,
        company_name,
        org_number=None,
        email_address=None,
        phone_number=None,
        address=None,
        area_id=None,
        status=None,
        notes=None,
    ):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO companies (
                company_name,
                org_number,
                email_address,
                phone_number,
                address,
                area_id,
                status,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, COALESCE(?, 'active'), ?)
            """,
            (
                company_name,
                org_number,
                email_address,
                phone_number,
                address,
                area_id,
                status,
                notes,
            ),
        )
        self.db.commit()
        return cur.lastrowid

    def update(
        self,
        company_id,
        company_name,
        org_number=None,
        email_address=None,
        phone_number=None,
        address=None,
        area_id=None,
        status=None,
        notes=None,
    ):
        self.db.execute(
            """
            UPDATE companies
               SET company_name=?,
                   org_number=?,
                   email_address=?,
                   phone_number=?,
                   address=?,
                   area_id=?,
                   status=?,
                   notes=?
             WHERE company_id=?
            """,
            (
                company_name,
                org_number,
                email_address,
                phone_number,
                address,
                area_id,
                status,
                notes,
                company_id,
            ),
        )
        self.db.commit()

    def delete(self, company_id):
        self.db.execute("DELETE FROM companies WHERE company_id=?", (company_id,))
        self.db.commit()
