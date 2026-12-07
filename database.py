import os
from dotenv import load_dotenv
import pyodbc

load_dotenv()

def get_connection():
    conn = pyodbc.connect(
        'DRIVER={ODBC Driver 18 for SQL Server};'
        f'SERVER={os.getenv("DB_SERVER")};'
        f'DATABASE={os.getenv("DB_NAME")};'
        f'UID={os.getenv("DB_USER")};'
        f'PWD={os.getenv("DB_PASSWORD")};'
        'encrypt=yes;'
        'TrustServerCertificate=yes;'
    )
    return conn
