import mysql.connector

DB_NAME = "complaint_db"

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database=DB_NAME
    )
