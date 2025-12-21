import sqlite3
import time

DB_NAME = "price_cache.db"
CACHE_EXPIRY = 86400  # 24h in seconds

#-- Init functions --#
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    #c.execute("""DROP TABLE IF EXISTS cache""")
   
    c.execute("""CREATE TABLE IF NOT EXISTS cache (
                query TEXT,
                store TEXT,
                product TEXT,
                price TEXT,
                unit TEXT,
                subtitle TEXT,
                category TEXT,
                timestamp INTEGER
            )""")
    conn.commit()
    conn.close()






#-- End of init functions --#

#-- Cache functions --#
def init_team():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute()
    conn.commit()
    conn.close()

def save_to_cache(query, store, product, price, unit, subtitle, category):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO cache VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
              (query, store, product, price, unit, subtitle, category, int(time.time())))
    conn.commit()
    conn.close()

def load_from_cache(query):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT store, product, price, unit, subtitle, category, timestamp FROM cache WHERE query=?",
              (query,))
    rows = c.fetchall()
    conn.close()

    valid = []
    for store, product, price, unit, subtitle, category, timestamp in rows:
        if time.time() - timestamp < CACHE_EXPIRY:
            valid.append((store, product, price, unit, subtitle, category))
    return valid
#-- End of cache functions --#

#-- Project functions --#

def create_project(name, due_date=0, priority=0):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO projects (name, due_date, priority, create_time)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
    """, (name, due_date, priority))
    conn.commit()
    conn.close()
   
def get_projects():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM projects WHERE archived = 0 ORDER BY priority DESC, create_time DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def add_to_project(project_id, item, store, price, unit, qty, subtitle, category):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO project (project_id, item, store, price, unit, quantity, subtitle, category)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (project_id, item, store, price, unit, qty, subtitle, category))
    conn.commit()
    conn.close()    

def load_project(project_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT id, item, store, price, quantity, unit, subtitle, category
        FROM project WHERE project_id=?
    """, (project_id,))
    rows = c.fetchall()
    conn.close()
    return rows

def archive_project(project_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE projects SET archived = 1 WHERE project_id = ?", (project_id,))
    conn.commit()
    conn.close()

def update_quantity(item_id, new_qty):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE project SET unit=? WHERE id=?", (new_qty, item_id))
    conn.commit()
    conn.close()


def delete_from_project(item_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM project WHERE id=?", (item_id,))
    conn.commit()
    conn.close()

def kill_cache_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DROP TABLE IF EXISTS cache")
    conn.commit()
    conn.close()    

def update_project(project_id, name=None, due_date=None, priority=None):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    if name is not None:
        c.execute("UPDATE projects SET name=?, update_time=CURRENT_TIMESTAMP WHERE project_id=?", (name, project_id))

    if due_date is not None:
        c.execute("UPDATE projects SET due_date=?, update_time=CURRENT_TIMESTAMP WHERE project_id=?", (due_date, project_id))

    if priority is not None:
        c.execute("UPDATE projects SET priority=?, update_time=CURRENT_TIMESTAMP WHERE project_id=?", (priority, project_id))

    conn.commit()
    conn.close()

def delete_project(project_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # ta bort allt material kopplat till projektet
    c.execute("DELETE FROM project WHERE project_id=?", (project_id,))

    # ta bort själva projektet
    c.execute("DELETE FROM projects WHERE project_id=?", (project_id,))

    conn.commit()
    conn.close()

def get_project(project_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT project_id, name, create_time, update_time, due_date, priority
        FROM projects WHERE project_id=? AND archived = 0
    """, (project_id,))
    row = c.fetchone()
    conn.close()
    return row

def update_project(project_id, name, due_date, priority):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
        UPDATE projects
        SET name=?, due_date=?, priority=?, update_time=CURRENT_TIMESTAMP
        WHERE project_id=?
    """, (name, due_date, priority, project_id))

    conn.commit()
    conn.close()
#-- End of project functions --#

#-- Task functions can be added here in the future --#
def add_task(project_id, title, start, end, progress, assigned_to, color, depends_on=None):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO tasks (project_id, title, start_date, end_date, progress, assigned_to, color, depends_on)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (project_id, title, start, end, progress, assigned_to, color, depends_on))
    conn.commit()
    conn.close()


def get_tasks(project_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT id, title, start_date, end_date, progress, assigned_to, color, depends_on
        FROM tasks WHERE project_id=? ORDER BY start_date
    """, (project_id,))
    rows = c.fetchall()
    conn.close()
    return rows

def update_task(task_id, start=None, end=None, progress=None):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if start is not None:
        c.execute("UPDATE tasks SET start_date=?, end_date=? WHERE id=?", (start, end, task_id))

    if progress is not None:
        c.execute("UPDATE tasks SET progress=? WHERE id=?", (progress, task_id))

    conn.commit()
    conn.close()

def delete_task(task_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()


#-- End of task functions --#

#-- Team functions --¤
def add_team_member(project_id, name, role, color):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO team (project_id, name, role, color)
        VALUES (?, ?, ?, ?)
    """, (project_id, name, role, color))
    conn.commit()
    conn.close()

def get_team(project_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, name, role, color FROM team WHERE project_id=?", (project_id,))
    rows = c.fetchall()
    conn.close()
    return rows

def delete_team_member(member_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM team WHERE id=?", (member_id,))
    conn.commit()
    conn.close()

def update_task(task_id, start=None, end=None, progress=None):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # Uppdatera datumen
    if start is not None:
        c.execute("UPDATE tasks SET start_date=?, end_date=? WHERE id=?", (start, end, task_id))

        # Auto-justera beroenden
        c.execute("SELECT id FROM tasks WHERE depends_on=?", (task_id,))
        deps = c.fetchall()
        for d in deps:
            c.execute("""
                UPDATE tasks 
                SET start_date=?, end_date=?, progress=0
                WHERE id=?
            """, (start, end, d[0]))

    if progress is not None:
        c.execute("UPDATE tasks SET progress=? WHERE id=?", (progress, task_id))

    conn.commit()
    conn.close()
#-- End Team functions --#
