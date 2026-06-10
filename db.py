import os
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error

load_dotenv()


def get_connection():
    """
    Creates and returns a new MySQL database connection.
    Each API route will call this when it needs to query the database.
    """
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", 3306)),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME", "it_helpdesk"),
        )
        return connection

    except Error as error:
        print(f"Database connection error: {error}")
        raise error