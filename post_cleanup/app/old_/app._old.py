
from flask import Flask, render_template, request
from backend_py.scraper import scrape_price

from old_.cache import (
    init_db, 
    init_project_table, 
    init_projects,
    create_project,
    get_projects, 
    add_to_project,
    init_tasks, 
    load_project, 
    delete_from_project,
    update_quantity,
    delete_project,
    update_project,
    get_project,
    add_task,
    get_tasks,
    init_tasks,
    delete_task,
    update_task,
    archive_project
)

init_db()
init_project_table()
init_projects()
init_tasks()

app = Flask(__name__)

HEADER_MAIN = """
<!DOCTYPE html>
<html>
<head>
    <link rel="stylesheet" href="/static/theme-darkblue.css"/>
</head>

<header class="topbar">
    <div class="topbar-left">
        <img src="/static/images/headerLogo.png" class="logo" alt="Logo">
    </div>

    <nav class="topbar-nav">
        <a href="/" class="nav-item">🏠 Projekt</a>
        <a href="/gantt" class="nav-item">📅 Tidsplan</a>
        <a href="/settings" class="nav-item">⚙️ Inställningar</a>
    </nav>

    <div class="topbar-right">
        <div class="profile-btn">👤</div>
    </div>
</header>
</html>"""

# ---------------- FLASK ROUTE ---------------- #
from datetime import datetime
@app.route("/gantt-overview")
def gantt_overview():
    projects = get_projects()

    kategoriserat = {
        "paborjade": [],
        "planerade": [],
        "icke_planerat": []
    }

    for p in projects:
        pid = p[0]
        name = p[1]

        tasks = get_tasks(pid)

        if not tasks:
            # Inga tasks = icke planerat
            kategoriserat["icke_planerat"].append({
                "id": pid,
                "name": name,
                "start": None,
                "end": None,
                "progress": 0,
                "delayed": False,
            })
            continue

        # Tasks finns → kolla status
        progress_values = [t[4] for t in tasks]

        if all(v == 0 for v in progress_values):
            status = "planerade"
        elif any(v > 0 for v in progress_values):
            status = "paborjade"

        # tidsintervall
        start = min([t[2] for t in tasks])
        end = max([t[3] for t in tasks])
        avg_progress = sum(progress_values) / len(progress_values)

        today = datetime.today().strftime("%Y-%m-%d")
        delayed = end < today if end else False

        kategoriserat[status].append({
            "id": pid,
            "name": name,
            "start": start,
            "end": end,
            "progress": avg_progress,
            "delayed": delayed,
        })

    return render_template(
        "gantt_overview.html",
        data=kategoriserat
    )


@app.route("/gantt_projects", methods=["GET", "POST"])
def gantt_projects():
    projects = get_projects()
    return render_template(
        "gantt_projects.html",
        HEADER_MAIN=HEADER_MAIN,
        projects=projects
    )

@app.route("/gantt/<int:project_id>", methods=["GET", "POST"])
def gantt_view(project_id):

    # Ny task från slide-in panel
    if "new_task" in request.form:
        add_task(
            project_id,
            request.form["title"],
            request.form["start_date"],
            request.form["end_date"],
            int(request.form.get("progress", 0) or 0),
            request.form.get("assigned_to", ""),
            request.form.get("color", "#4880ff"),
            request.form.get("depends_on") or None,
        )

    # Delete task (från modal)
    if "delete_task" in request.form:
        delete_task(request.form["delete_task"])

    # Edit-task via modal
    if "edit_task" in request.form:
        task_id = request.form["edit_task"]
        start = request.form.get("edit_start")
        end = request.form.get("edit_end")
        progress = request.form.get("edit_progress")
        title = request.form.get("edit_title")
        color = request.form.get("edit_color") or "#4880ff"
        assigned = request.form.get("edit_assigned", "")

        # Uppdatera huvudfält
        update_task(task_id, start=start, end=end, progress=progress)

        # Om du har extra funktioner för titel/färg/ansvarig kan du lägga dem här
        # t.ex. update_task_meta(task_id, title, color, assigned)

    # Drag & drop (AJAX JSON)
    if request.is_json:
        data = request.get_json()
        update_task(data["id"], start=data["start"], end=data["end"])
        return "OK"

    # Hämta tasks från DB
    tasks = get_tasks(project_id)

    today = datetime.today().strftime("%Y-%m-%d")
    done = len([t for t in tasks if t[4] == 100])
    doing = len([t for t in tasks if 0 < t[4] < 100])
    not_started = len([t for t in tasks if t[4] == 0])
    delayed = len([t for t in tasks if t[3] < today])

    tasks_json = [
        {
            "id": t[0],
            "name": t[1],
            "start": t[2],
            "end": t[3],
            "progress": t[4],
            "custom_class": t[6],        # color från DB
            "dependencies": str(t[7]) if t[7] else "",
            "assigned_to": t[5],
        }
        for t in tasks
    ]

    return render_template(
        "gantt_projects.html",
        HEADER_MAIN = HEADER_MAIN,
        project_id=project_id,
        tasks=tasks_json,
        tasks_raw=tasks,
        done_count=done,
        progress_count=doing,
        not_started=not_started,
        delayed=delayed,
    )

@app.route("/projects", methods=["GET", "POST"])
def projects_view():
    projects = get_projects()
    if "archive_project" in request.form:
        archive_project(request.form["archive_project"])
        projects = get_projects()
        return render_template("projektlista.html", HEADER_MAIN=HEADER_MAIN, projects=projects)

    # Skapa nytt projekt
    if "new_project" in request.form:
        name = request.form["new_project"]
        due = request.form.get("new_due", "")
        due = due if due else 0
        priority = int(request.form.get("new_priority", 0))
        create_project(name, due, priority)
        projects = get_projects()

    # Ta bort projekt
    if "delete_project" in request.form:
        delete_project(request.form["delete_project"])
        projects = get_projects()
        return render_template("projektlista.html", HEADER_MAIN = HEADER_MAIN, projects=projects)

    # Spara redigerat projekt
    if "save_project" in request.form:
        project_id = request.form["save_project"]
        name = request.form["name"]
        due_date = request.form["due_date"] if request.form["due_date"] else 0
        priority = int(request.form["priority"])
        update_project(project_id, name, due_date, priority)
        projects = get_projects()
       
        return render_template("projektlista.html", HEADER_MAIN = HEADER_MAIN, projects=projects)

    # Öppna redigeringsvy
    if "edit_project" in request.form:
        project_id = request.form["edit_project"]
        project = get_project(project_id)
        return render_template("redigera_project.html",
                                      project_id=project_id,
                                      project=project)

    return render_template("projektlista.html",HEADER_MAIN = HEADER_MAIN, projects=projects)

@app.route("/", methods=["GET", "POST"])
def index():
    # Om ingen project_id anges → skicka användaren till /projects
    if request.method == "GET" and "project_id" not in request.args and "project_id" not in request.form:
        return """<meta http-equiv='refresh' content='0; url=/projects'>"""

    projects = get_projects()

    # Välj rätt projekt
    if "project_id" in request.form:
        print(request.form["project_id"])
        selected_project_id = int(request.form["project_id"])
    else:
        selected_project_id = projects[0][0] if projects else None

    # Skapa nytt projekt
    if "new_project" in request.form:
        create_project(request.form["new_project"])
        projects = get_projects()
        selected_project_id = projects[-1][0]  # välj det nya projektet

    # Ta bort rad
    if "delete" in request.form:
        delete_from_project(request.form["delete"])

    # Uppdatera antal
    if "update_qty" in request.form:
        update_quantity(request.form["update_qty"], request.form["qty_value"])

    results = None
    cheapest = None
    cache = False

    # Sökning
    if "q" in request.form:
        query = request.form["q"]
        results, cache, message = scrape_price(query)


        cheapest = sorted(results, key=lambda x: extract(x[2]))[0]

    else:
        query = ""

    # Lägg till i projekt
    if "add_item" in request.form:
        add_to_project(
            selected_project_id,
            request.form["add_item"],
            request.form["add_store"],
            request.form["add_price"],
            request.form.get("add_unit", ""),
            request.form.get("qty", 1),
            request.form.get("add_subtitle", ""),
            request.form.get("add_category", "")
)

    # Ladda projekt
    project = load_project(selected_project_id)
    totals = []


    total_cost = 0
    for id, item, store, price, qty, unit, subtitle, category in project:
        cost = extract(price) * float(qty) / 100
        total_cost += cost
        totals.append(cost)

    return render_template(
        "kalkyl.html",
        HEADER_MAIN = HEADER_MAIN,
        results=results,
        cheapest=cheapest,
        query=query,
        cache=cache,
        project=project,
        projects=projects,
        selected_project_id=selected_project_id,
        project_totals=totals,
        total_cost=round(total_cost, 2)
    )
def extract(price_text):
    cleaned = price_text.lower().replace("kr", "").replace(",", ".")
    cleaned = "".join(c for c in cleaned if c.isdigit() or c == ".")
    
    # Om fler än en punkt → behåll bara sista decimalpunkt
    if cleaned.count(".") > 1:
        parts = cleaned.split(".")
        cleaned = "".join(parts[:-1]) + "." + parts[-1]

    try:
        return float(cleaned)
    except:
        return 0.0

if __name__ == "__main__":
    print("Starting server...")
    app.run(debug=True, port=8000)
