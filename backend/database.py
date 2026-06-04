import mysql.connector
from mysql.connector import Error
import os
from typing import Optional, Dict, List
import bcrypt
import json
from datetime import datetime

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.connect()
        self.create_tables()

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=os.getenv('DB_HOST', 'localhost'),
                database=os.getenv('DB_NAME', 'coding_platform'),
                user=os.getenv('DB_USER', 'root'),
                password=os.getenv('DB_PASSWORD', 'password')
            )
            print("Connected to MySQL database")
        except Error as e:
            print(f"Error connecting to MySQL: {e}")

    def create_tables(self):
        cursor = self.connection.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id VARCHAR(36) PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                username VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL,
                preferences JSON
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id VARCHAR(36) PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                owner_id VARCHAR(36),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (owner_id) REFERENCES users(id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS code_executions (
                id VARCHAR(36) PRIMARY KEY,
                user_id VARCHAR(36),
                session_id VARCHAR(36),
                code TEXT NOT NULL,
                language VARCHAR(50) NOT NULL,
                input_data TEXT,
                output TEXT,
                error_message TEXT,
                execution_time INTEGER,
                status VARCHAR(50),
                complexity_result JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ai_conversations (
                id VARCHAR(36) PRIMARY KEY,
                user_id VARCHAR(36),
                session_id VARCHAR(36),
                question TEXT NOT NULL,
                response TEXT NOT NULL,
                code_context TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            )
        """)
        
        self.connection.commit()
        cursor.close()

    def create_user(self, email: str, username: str, password: str) -> str:
        import uuid
        user_id = str(uuid.uuid4())
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO users (id, email, username, password_hash)
            VALUES (%s, %s, %s, %s)
        """, (user_id, email, username, password_hash))
        self.connection.commit()
        cursor.close()
        return user_id

    def authenticate_user(self, email: str, password: str) -> Optional[Dict]:
        cursor = self.connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            cursor = self.connection.cursor()
            cursor.execute("UPDATE users SET last_login = NOW() WHERE id = %s", (user['id'],))
            self.connection.commit()
            cursor.close()
            return user
        return None

    def save_execution(self, execution_data: Dict) -> str:
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO code_executions 
            (id, user_id, session_id, code, language, input_data, output, error_message, 
             execution_time, status, complexity_result)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            execution_data['id'], execution_data.get('user_id'), execution_data.get('session_id'),
            execution_data['code'], execution_data['language'], execution_data.get('input_data'),
            execution_data.get('output'), execution_data.get('error_message'),
            execution_data.get('execution_time'), execution_data['status'],
            json.dumps(execution_data.get('complexity_result'))
        ))
        self.connection.commit()
        cursor.close()
        return execution_data['id']

    def create_session(self, name: str, owner_id: str) -> str:
        import uuid
        session_id = str(uuid.uuid4())
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO sessions (id, name, owner_id)
            VALUES (%s, %s, %s)
        """, (session_id, name, owner_id))
        self.connection.commit()
        cursor.close()
        return session_id

db = DatabaseManager()