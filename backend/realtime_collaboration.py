import asyncio
from typing import Dict, Set
import json
from datetime import datetime

class CollaborationManager:
    def __init__(self):
        self.active_sessions: Dict[str, Dict] = {}
        self.user_sessions: Dict[str, str] = {}
    
    def create_session(self, session_id: str, owner_id: str):
        """Create new collaboration session"""
        self.active_sessions[session_id] = {
            'owner_id': owner_id,
            'users': {owner_id},
            'code': '',
            'language': 'python',
            'created_at': datetime.utcnow().isoformat(),
            'last_activity': datetime.utcnow().isoformat()
        }
        self.user_sessions[owner_id] = session_id
    
    def join_session(self, session_id: str, user_id: str):
        """Add user to session"""
        if session_id in self.active_sessions:
            self.active_sessions[session_id]['users'].add(user_id)
            self.user_sessions[user_id] = session_id
            return True
        return False
    
    def leave_session(self, user_id: str):
        """Remove user from session"""
        if user_id in self.user_sessions:
            session_id = self.user_sessions[user_id]
            if session_id in self.active_sessions:
                self.active_sessions[session_id]['users'].discard(user_id)
                if not self.active_sessions[session_id]['users']:
                    del self.active_sessions[session_id]
            del self.user_sessions[user_id]
    
    def update_code(self, session_id: str, code: str, user_id: str):
        """Update code in session"""
        if session_id in self.active_sessions:
            self.active_sessions[session_id]['code'] = code
            self.active_sessions[session_id]['last_activity'] = datetime.utcnow().isoformat()
            return True
        return False
    
    def get_session_data(self, session_id: str):
        """Get session data"""
        return self.active_sessions.get(session_id)

collaboration_manager = CollaborationManager()