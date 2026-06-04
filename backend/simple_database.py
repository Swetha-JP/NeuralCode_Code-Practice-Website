import json
import os
import uuid
import bcrypt
from datetime import datetime
from typing import Optional, Dict, List

class SimpleDatabase:
    def __init__(self):
        self.users_file = "users.json"
        self.executions_file = "executions.json"
        self.conversations_file = "conversations.json"
        self.debug_sessions_file = "debug_sessions.json"
        self._ensure_files()

    def _ensure_files(self):
        for file in [self.users_file, self.executions_file, self.conversations_file, self.debug_sessions_file]:
            if not os.path.exists(file):
                with open(file, 'w') as f:
                    json.dump([], f)

    def _load_data(self, filename):
        with open(filename, 'r') as f:
            return json.load(f)

    def _save_data(self, filename, data):
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2, default=str)

    def create_user(self, email: str, username: str, password: str) -> str:
        users = self._load_data(self.users_file)
        
        # Check if user exists
        for user in users:
            if user['email'] == email:
                raise Exception("User already exists")
        
        user_id = str(uuid.uuid4())
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        user = {
            'id': user_id,
            'email': email,
            'username': username,
            'password_hash': password_hash,
            'created_at': datetime.utcnow().isoformat(),
            'last_login': None
        }
        
        users.append(user)
        self._save_data(self.users_file, users)
        return user_id

    def authenticate_user(self, email: str, password: str) -> Optional[Dict]:
        users = self._load_data(self.users_file)
        
        for user in users:
            if user['email'] == email:
                if bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
                    # Update last login
                    user['last_login'] = datetime.utcnow().isoformat()
                    self._save_data(self.users_file, users)
                    return user
        return None

    def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        users = self._load_data(self.users_file)
        for user in users:
            if user['id'] == user_id:
                return {k: v for k, v in user.items() if k != 'password_hash'}
        return None

    def save_execution(self, execution_data: Dict) -> str:
        executions = self._load_data(self.executions_file)
        executions.append(execution_data)
        self._save_data(self.executions_file, executions)
        return execution_data['id']

    def get_execution(self, execution_id: str) -> Optional[Dict]:
        executions = self._load_data(self.executions_file)
        for execution in executions:
            if execution['id'] == execution_id:
                return execution
        return None

    def create_session(self, name: str, owner_id: str) -> str:
        session_id = str(uuid.uuid4())
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict]:
        return {
            'id': session_id,
            'name': 'Sample Session',
            'created_at': datetime.utcnow().isoformat()
        }

    def save_ai_conversation(self, user_id: str, session_id: str, question: str, response: str, code_context: str = None) -> str:
        conversations = self._load_data(self.conversations_file)
        conversation_id = str(uuid.uuid4())
        
        conversation = {
            'id': conversation_id,
            'user_id': user_id,
            'session_id': session_id,
            'question': question,
            'response': response,
            'code_context': code_context,
            'created_at': datetime.utcnow().isoformat()
        }
        
        conversations.append(conversation)
        self._save_data(self.conversations_file, conversations)
        return conversation_id

    def get_ai_history(self, user_id: str, session_id: str = None) -> List[Dict]:
        conversations = self._load_data(self.conversations_file)
        user_conversations = [c for c in conversations if c['user_id'] == user_id]
        return user_conversations[-50:]  # Last 50 conversations
    
    def save_debug_session(self, debug_data: Dict) -> str:
        """Save debugging session data"""
        debug_sessions = self._load_data(self.debug_sessions_file)
        debug_data['created_at'] = datetime.utcnow().isoformat()
        debug_sessions.append(debug_data)
        self._save_data(self.debug_sessions_file, debug_sessions)
        return debug_data['id']
    
    def get_debug_session(self, session_id: str) -> Optional[Dict]:
        """Get debugging session by ID"""
        debug_sessions = self._load_data(self.debug_sessions_file)
        for session in debug_sessions:
            if session['id'] == session_id:
                return session
        return None
    
    def get_user_debug_sessions(self, user_id: str) -> List[Dict]:
        """Get all debug sessions for a user"""
        debug_sessions = self._load_data(self.debug_sessions_file)
        user_sessions = [s for s in debug_sessions if s['user_id'] == user_id]
        return sorted(user_sessions, key=lambda x: x['created_at'], reverse=True)[:20]

db = SimpleDatabase()