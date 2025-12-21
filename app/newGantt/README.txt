Unified Gantt UI bundle

Files:
- templates/gantt.html            -> Example Jinja template wired for unified gantt
- static/css/gantt-theme.css      -> Dark blue unified Gantt theme
- static/js/gantt.js              -> Gantt engine (timeline, bars, drag, groups, modes)

Integrate:
1. Copy gantt-theme.css to your /static/css folder.
2. Copy gantt.js to your /static/js folder.
3. Replace your existing gantt template content with templates/gantt.html content (or merge by hand).
4. Ensure your Flask view passes: project, summary, tasks, grouped_tasks.
