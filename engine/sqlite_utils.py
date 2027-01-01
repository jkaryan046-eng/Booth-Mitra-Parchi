import sqlite3
from contextlib import contextmanager


@contextmanager
def sqlite_connection(path):
    connection = sqlite3.connect(str(path))
    try:
        with connection:
            yield connection
    finally:
        connection.close()
