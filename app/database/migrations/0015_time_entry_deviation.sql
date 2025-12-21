-- Link time entries to deviations
ALTER TABLE time_entry
    ADD COLUMN deviation_id INTEGER REFERENCES project_deviation(deviation_id);

CREATE INDEX IF NOT EXISTS idx_time_entry_deviation ON time_entry(deviation_id);
