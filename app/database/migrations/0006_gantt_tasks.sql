ALTER TABLE gantt_task
  ADD COLUMN is_subheader BOOLEAN NOT NULL DEFAULT false;

ALTER TABLE gantt_task
  ADD COLUMN group_id INTEGER NULL REFERENCES gantt_task(id);

-- Optional performance improvements for grouping/order
CREATE INDEX IF NOT EXISTS idx_gantt_task_group_id ON gantt_task(group_id);
CREATE INDEX IF NOT EXISTS idx_gantt_task_sort_order ON gantt_task(sort_order);
