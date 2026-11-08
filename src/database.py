"""Shared MySQL connection used by every application module."""
import mysql.connector
from config import database_settings

def get_connection():
    return mysql.connector.connect(**database_settings())

if __name__ == "__main__":
    connection = get_connection()
    try:
        print("Connected to MySQL successfully!" if connection.is_connected() else "Not connected")
    finally:
        connection.close()
