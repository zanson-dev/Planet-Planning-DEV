-- Add a type column to classify tasks/subheaders/categories
ALTER TABLE gantt_task
  ADD COLUMN type TEXT NOT NULL DEFAULT 'task';

-- Backfill existing subheaders
UPDATE gantt_task
   SET type = 'subheader'
 WHERE is_subheader = 1;
