import subprocess
import tempfile
import os
import psutil
import time

class MemoryProfiler:
    def __init__(self):
        self.install_memory_profiler()
    
    def install_memory_profiler(self):
        try:
            subprocess.run(['pip', 'install', 'memory-profiler', 'psutil'], check=True, capture_output=True)
        except:
            pass
    
    def profile_memory_usage(self, code: str, language: str = 'python'):
        """Profile memory usage of code execution"""
        if language != 'python':
            return {'error': 'Memory profiling only available for Python'}
        
        try:
            # Add memory profiler decorator
            profiled_code = f"""
from memory_profiler import profile
import psutil
import os

@profile
def main():
{self._indent_code(code)}

if __name__ == '__main__':
    process = psutil.Process(os.getpid())
    initial_memory = process.memory_info().rss / 1024 / 1024  # MB
    print(f"Initial memory: {{initial_memory:.2f}} MB")
    
    main()
    
    final_memory = process.memory_info().rss / 1024 / 1024  # MB
    print(f"Final memory: {{final_memory:.2f}} MB")
    print(f"Memory difference: {{final_memory - initial_memory:.2f}} MB")
"""
            
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(profiled_code)
                temp_path = f.name
            
            result = subprocess.run(['python', temp_path], capture_output=True, text=True, timeout=10)
            os.unlink(temp_path)
            
            return {
                'memory_profile': result.stdout,
                'memory_errors': result.stderr,
                'success': result.returncode == 0
            }
            
        except Exception as e:
            return {'error': str(e), 'success': False}
    
    def _indent_code(self, code: str) -> str:
        """Indent code for function body"""
        lines = code.split('\n')
        indented_lines = ['    ' + line for line in lines]
        return '\n'.join(indented_lines)
    
    def get_system_resources(self):
        """Get current system resource usage"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('C:\\' if os.name == 'nt' else '/')
            
            return {
                'cpu_usage': cpu_percent,
                'memory_total': memory.total / (1024**3),  # GB
                'memory_available': memory.available / (1024**3),  # GB
                'memory_percent': memory.percent,
                'disk_total': disk.total / (1024**3),  # GB
                'disk_free': disk.free / (1024**3),  # GB
                'disk_percent': (disk.used / disk.total) * 100
            }
        except Exception as e:
            return {'error': str(e)}

memory_profiler = MemoryProfiler()