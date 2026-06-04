from pymongo import MongoClient
from datetime import datetime
import os
from typing import Dict, List, Optional

class MongoDBService:
    def __init__(self):
        try:
            # Try MongoDB Atlas connection first, fallback to local
            mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
            self.client = MongoClient(mongo_uri)
            self.db = self.client.neuralcode
            self.available = True
        except:
            self.available = False
    
    def create_user(self, email: str, username: str, password_hash: str) -> str:
        """Create new user in MongoDB"""
        if not self.available:
            return None
        
        user_data = {
            'email': email,
            'username': username,
            'password_hash': password_hash,
            'created_at': datetime.utcnow(),
            'last_login': datetime.utcnow()
        }
        
        result = self.db.users.insert_one(user_data)
        return str(result.inserted_id)
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        if not self.available:
            return None
        return self.db.users.find_one({'email': email})
    
    def save_execution(self, execution_data: Dict) -> str:
        """Save code execution result"""
        if not self.available:
            return None
        
        execution_data['timestamp'] = datetime.utcnow()
        result = self.db.executions.insert_one(execution_data)
        return str(result.inserted_id)
    
    def save_ai_conversation(self, user_id: str, question: str, response: str, code_context: str) -> str:
        """Save AI conversation"""
        if not self.available:
            return None
        
        conversation = {
            'user_id': user_id,
            'question': question,
            'response': response,
            'code_context': code_context,
            'timestamp': datetime.utcnow()
        }
        
        result = self.db.conversations.insert_one(conversation)
        return str(result.inserted_id)
    
    def get_user_history(self, user_id: str, limit: int = 50) -> List[Dict]:
        """Get user's execution history"""
        if not self.available:
            return []
        
        return list(self.db.executions.find(
            {'user_id': user_id}
        ).sort('timestamp', -1).limit(limit))

mongodb_service = MongoDBService()