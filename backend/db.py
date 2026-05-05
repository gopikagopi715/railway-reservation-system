import pymysql
import pymysql.cursors
from pathlib import Path

from backend.seed_data import STATIONS, TRAINS

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

class CursorWrapper:
    def __init__(self, cursor):
        self.cursor = cursor

    def fetchone(self):
        return self.cursor.fetchone()

    def fetchall(self):
        return self.cursor.fetchall()

    @property
    def lastrowid(self):
        return self.cursor.lastrowid

class ConnWrapper:
    def __init__(self, conn):
        self.conn = conn

    def execute(self, query, params=None):
        # Escape any existing % signs so they aren't parsed by pymysql as format specifiers
        mysql_query = query.replace('%', '%%')
        # Replace sqlite3 ? placeholders with MySQL %s placeholders
        mysql_query = mysql_query.replace('?', '%s')
        cur = self.conn.cursor()
        cur.execute(mysql_query, params)
        return CursorWrapper(cur)

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is None:
                self.commit()
            else:
                self.rollback()
        finally:
            self.conn.close()

def get_conn() -> ConnWrapper:
    # We assume 'railway' is the database name in XAMPP
    # First, try to connect to the database. If it doesn't exist, connect without db and create it.
    try:
        raw_conn = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='railway',
            cursorclass=pymysql.cursors.DictCursor
        )
    except pymysql.err.OperationalError as e:
        # Error 1049 is 'Unknown database'
        if e.args[0] == 1049:
            init_raw_conn = pymysql.connect(
                host='localhost',
                user='root',
                password=''
            )
            with init_raw_conn.cursor() as cur:
                cur.execute("CREATE DATABASE IF NOT EXISTS railway")
            init_raw_conn.commit()
            init_raw_conn.close()
            
            raw_conn = pymysql.connect(
                host='localhost',
                user='root',
                password='',
                database='railway',
                cursorclass=pymysql.cursors.DictCursor
            )
        else:
            raise e
            
    return ConnWrapper(raw_conn)

def init_db() -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    # Split schema by ';' to execute statements individually since pymysql doesn't have executescript
    statements = [stmt.strip() for stmt in schema.split(';') if stmt.strip()]
    
    with get_conn() as conn:
        for stmt in statements:
            conn.execute(stmt)
        _seed_if_empty(conn)


def _seed_if_empty(conn: ConnWrapper) -> None:
    cur = conn.execute("SELECT COUNT(*) AS c FROM stations")
    if cur.fetchone()["c"] > 0:
        return
    for name in STATIONS:
        conn.execute("INSERT INTO stations (name) VALUES (?)", (name,))
    for t in TRAINS:
        conn.execute(
            """
            INSERT INTO trains (id, name, from_station, to_station, dep, arr, duration)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (t["id"], t["name"], t["from_station"], t["to_station"], t["dep"], t["arr"], t["duration"]),
        )
    conn.commit()

DB_PATH = "mysql"
