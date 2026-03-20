ALTER TABLE companies
  ADD COLUMN area_id INTEGER REFERENCES area(area_id);

CREATE INDEX IF NOT EXISTS idx_companies_area_id
  ON companies(area_id);

-- Backfill area on company from existing customer rows (first non-null area per company).
UPDATE companies
   SET area_id = (
       SELECT MIN(cl.area_id)
         FROM clientlist cl
        WHERE cl.company_id = companies.company_id
          AND cl.area_id IS NOT NULL
   )
 WHERE area_id IS NULL;
