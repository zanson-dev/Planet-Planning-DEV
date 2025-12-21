import sys, json
from context_engine import get_context
from dao.user_dao import UserDAO
from dao.project_dao import ProjectDAO
from auth.hash import hash_password

def create_user(username, password, role="user"):
    db = get_context("db")
    dao = UserDAO(db)
    hashed = hash_password(password)
    user_id = dao.create(username, hashed, role)
    print(f"User '{username}' created with ID {user_id}")

def list_projects():
    db = get_context("db")
    dao = ProjectDAO(db)
    for project in dao.all():
        print(f"[{project['id']}] {project['name']}")

def new_project(name, description=""):
    db = get_context("db")
    dao = ProjectDAO(db)
    pid = dao.create(name, description)
    print(f"Project '{name}' created with ID {pid}")

def help():
    print("""
Admin CLI commands:

  create-user <username> <password> [role]
  list-projects
  new-project <project name> [description]
""")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        help()
        sys.exit(0)

    cmd = sys.argv[1]

    if cmd == "create-user":
        create_user(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv)>4 else "user")

    elif cmd == "list-projects":
        list_projects()

    elif cmd == "new-project":
        new_project(sys.argv[2], sys.argv[3] if len(sys.argv)>3 else "")

    else:
        help()
