
import os, sqlite3  
from config import DB_FILE
from context_engine import set_context 

def get_connection(conn):
    conn = sqlite3.connect(DB_FILE, check_same_thread=False) 
    conn.row_factory = sqlite3.Row # return rows as dictionaries
    set_context("db", conn)
    