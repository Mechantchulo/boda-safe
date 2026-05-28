
import os
from dotenv import load_dotenv
load_dotenv()
from psycopg2 import pool

# Create connection pool (reusable connections)
db_pool = pool.SimpleConnectionPool(
    1,  # min connections
    20, # max connections
    dsn=os.getenv("DATABASE_URL")
)

def get_db_connection():
    """Get a connection from the pool."""
    return db_pool.getconn()

def return_db_connection(conn):
    """Return connection to pool."""
    db_pool.putconn(conn)
