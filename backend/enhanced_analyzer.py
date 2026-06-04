import subprocess
import json
import tempfile
import os

class EnhancedAnalyzer:
    def __init__(self):
        self.install_radon()
    
    def install_radon(self):
        """Install radon if not available"""
        try:
            import radon
        except ImportError:
            try:
                subprocess.run(['pip', 'install', 'radon'], check=True, capture_output=True)
            except Exception as e:
                print(f"Failed to install radon: {e}")
                pass
    
    def analyze_with_radon(self, code: str, language: str = 'python'):
        """Enhanced analysis using radon for Python code"""
        if language != 'python':
            return None
            
        try:
            # Create temp file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_path = f.name
            
            # Run radon analysis
            cc_result = subprocess.run(['radon', 'cc', temp_path, '-j'], 
                                     capture_output=True, text=True)
            mi_result = subprocess.run(['radon', 'mi', temp_path, '-j'], 
                                     capture_output=True, text=True)
            
            # Clean up
            os.unlink(temp_path)
            
            analysis = {
                'cyclomatic_complexity': json.loads(cc_result.stdout) if cc_result.stdout else {},
                'maintainability_index': json.loads(mi_result.stdout) if mi_result.stdout else {},
                'quality_grade': self._get_quality_grade(cc_result.stdout, mi_result.stdout)
            }
            
            return analysis
            
        except Exception as e:
            return {'error': str(e)}
    
    def _get_quality_grade(self, cc_output, mi_output):
        """Calculate overall code quality grade"""
        try:
            if 'A' in cc_output and 'A' in mi_output:
                return 'A - Excellent'
            elif 'B' in cc_output or 'B' in mi_output:
                return 'B - Good'
            elif 'C' in cc_output or 'C' in mi_output:
                return 'C - Fair'
            else:
                return 'D - Needs Improvement'
        except:
            return 'Unknown'

analyzer = EnhancedAnalyzer()