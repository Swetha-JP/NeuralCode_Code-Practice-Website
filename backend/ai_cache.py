import hashlib
import json
import time
from typing import Dict, Optional

class AICache:
    def __init__(self, max_size: int = 1000, ttl: int = 3600):
        self.cache = {}
        self.max_size = max_size
        self.ttl = ttl  # Time to live in seconds
    
    def _get_cache_key(self, code: str, question: str = "") -> str:
        """Generate cache key from code and question"""
        content = f"{code}:{question}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def get(self, code: str, question: str = "") -> Optional[str]:
        """Get cached response"""
        key = self._get_cache_key(code, question)
        
        if key in self.cache:
            entry = self.cache[key]
            # Check if cache entry is still valid
            if time.time() - entry['timestamp'] < self.ttl:
                return entry['response']
            else:
                # Remove expired entry
                del self.cache[key]
        
        return None
    
    def set(self, code: str, question: str, response: str):
        """Cache response"""
        key = self._get_cache_key(code, question)
        
        # Remove oldest entries if cache is full
        if len(self.cache) >= self.max_size:
            oldest_key = min(self.cache.keys(), 
                           key=lambda k: self.cache[k]['timestamp'])
            del self.cache[oldest_key]
        
        self.cache[key] = {
            'response': response,
            'timestamp': time.time()
        }
    
    def clear(self):
        """Clear all cache"""
        self.cache.clear()

# Global cache instance
ai_cache = AICache()