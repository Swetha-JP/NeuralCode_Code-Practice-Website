import mysql.connector
from mysql.connector import Error

try:
    connection = mysql.connector.connect(
        host='localhost',
        database='coding_platform',
        user='root',
        password='root'
    )
    
    if connection.is_connected():
        print("MySQL connection successful!")
        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE();")
        db_name = cursor.fetchone()
        print(f"Connected to database: {db_name[0]}")
        cursor.close()
        connection.close()
    
except Error as e:
    print(f"MySQL connection failed: {e}")
    print("\nTroubleshooting:")
    print("1. Check if MySQL service is running")
    print("2. Verify username/password: root/root")
    print("3. Make sure database 'coding_platform' exists")
    print("4. Check if MySQL is on port 3306")