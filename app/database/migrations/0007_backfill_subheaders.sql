-- Backfill subheader flags and group_id based on existing data
-- Marks rows with dependencies='__subheader__' as subheaders
-- Assigns group_id for tasks to the nearest preceding subheader per project

UPDATE gantt_task
SET is_subheader = 1
WHERE dependencies = '__subheader__';

UPDATE gantt_task
SET is_subheader = COALESCE(is_subheader, 0);

WITH ordered AS (
    SELECT
        task_id,
        project_id,
        is_subheader,
        sort_order,
        LAG(CASE WHEN is_subheader THEN task_id END)
          OVER (PARTITION BY project_id ORDER BY sort_order, task_id) AS last_sub
    FROM gantt_task
)
UPDATE gantt_task AS t
SET group_id = o.last_sub
FROM ordered o
WHERE t.task_id = o.task_id
  AND o.is_subheader = 0;

-- Ensure subheaders themselves have no parent
UPDATE gantt_task
SET group_id = NULL
WHERE is_subheader = 1;
