import sqlite3
import time
from dotenv import load_dotenv
import os



# --- Init Environment for DB --->
load_dotenv()
DB_NAME = os.getenv('DB_NAME', 'planet_planning_db')
CASHE_EXPIRY = os.getenv('DB_NAME',86400)
# ----- END -->#



# -- Start up databases --#
from pscript.cashe import *
from pscript.projects import *
from pscript.project import *
from pscript.tasks import *
from pscript.team import *

def init_Database():

    conn = sqlite3.connect(DB_NAME, check_same_thread=False)

    init_cashe_db_con(DB_NAME, conn)  #cashe table for storing temporary data
    init_projects(DB_NAME, conn)      #projects table for storing the project as a whole
    init_project_table(DB_NAME, conn) #project table for storing projects more in depth data
    init_tasks(DB_NAME, conn)         #tasks tabe for storing data for the calculation process
    init_team(DB_NAME, conn)          #team table for storing data abour your team

    return conn
# --- END init database and create necessary tables --># 




