import asyncio
import time
from functools import wraps
from typing import Dict, Any, Callable
import json

class PerformanceOptimizer:
    def __init__(self):
        self.cache = {}
        self.cache_hits = 0
        self.cache_misses = 0
        self.execution_times = {}
    
    def cache_result(self, ttl: int = 300):
        """Cache function results with TTL"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            async def wrapper(*args, **kwargs):
                # Create cache key
                cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
                
                # Check cache
                if cache_key in self.cache:
                    cached_data, timestamp = self.cache[cache_key]
                    if time.time() - timestamp < ttl:
                        self.cache_hits += 1
                        return cached_data
                
                # Execute function
                start_time = time.time()
                result = await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
                execution_time = time.time() - start_time
                
                # Cache result
                self.cache[cache_key] = (result, time.time())
                self.cache_misses += 1
                
                # Track performance
                if func.__name__ not in self.execution_times:
                    self.execution_times[func.__name__] = []
                self.execution_times[func.__name__].append(execution_time)
                
                return result
            return wrapper
        return decorator
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        avg_times = {}
        for func_name, times in self.execution_times.items():
            avg_times[func_name] = {
                'avg_time': sum(times) / len(times),
                'min_time': min(times),
                'max_time': max(times),
                'call_count': len(times)
            }
        
        return {
            'cache_stats': {
                'hits': self.cache_hits,
                'misses': self.cache_misses,
                'hit_ratio': self.cache_hits / (self.cache_hits + self.cache_misses) if (self.cache_hits + self.cache_misses) > 0 else 0
            },
            'function_performance': avg_times,
            'total_cached_items': len(self.cache)
        }
    
    def clear_cache(self):
        """Clear all cached data"""
        self.cache.clear()
        self.cache_hits = 0
        self.cache_misses = 0

# Global optimizer instance
performance_optimizer = PerformanceOptimizer()

# Optimized analysis function
@performance_optimizer.cache_result(ttl=600)  # Cache for 10 minutes
def cached_complexity_analysis(code: str, language: str) -> Dict:
    """Cached complexity analysis for better performance"""
    from enhanced_analyzer import enhanced_analyzer
    return enhanced_analyzer.analyze_comprehensive(code, language)

@performance_optimizer.cache_result(ttl=300)  # Cache for 5 minutes
def cached_ai_response(code: str, question: str) -> str:
    """Cached AI responses for common questions"""
    from free_ai_service import free_ai_service
    return free_ai_service.analyze_code_with_ai(code, question)