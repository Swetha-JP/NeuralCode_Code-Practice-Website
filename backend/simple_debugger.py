import ast
import sys
import io
import traceback
import json
from typing import Dict, List, Any, Optional
from contextlib import redirect_stdout, redirect_stderr
import uuid
import time

class SimpleDebugger:
    def __init__(self):
        self.sessions = {}
        self.breakpoints = {}
    
    def debug_execute(self, code: str, session_id: str = None) -> Dict[str, Any]:
        """Execute code with simple, clear debugging"""
        session_id = session_id or str(uuid.uuid4())
        
        try:
            # Parse and validate code
            tree = ast.parse(code)
            
            # Execute with line-by-line tracking
            result = self._execute_with_simple_trace(code, session_id)
            
            return {
                "success": True,
                "session_id": session_id,
                "output": result["output"],
                "error": result["error"],
                "trace": result["trace"],
                "variables": result["variables"],
                "summary": result["summary"]
            }
            
        except SyntaxError as e:
            return {
                "success": False,
                "error": f"Code has a syntax error on line {e.lineno}: {e.msg}",
                "line": e.lineno
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Error: {str(e)}",
                "traceback": traceback.format_exc()
            }
    
    def _execute_with_simple_trace(self, code: str, session_id: str) -> Dict[str, Any]:
        """Execute code with simple line tracking"""
        output_buffer = io.StringIO()
        error_buffer = io.StringIO()
        
        # Split code into lines for tracking
        lines = code.strip().split('\n')
        trace = []
        all_variables = {}
        
        # Create execution environment
        exec_globals = {'__builtins__': __builtins__}
        exec_locals = {}
        
        try:
            with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
                # Execute line by line to track variables
                for i, line in enumerate(lines, 1):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    try:
                        # Execute the line
                        exec(line, exec_globals, exec_locals)
                        
                        # Capture variables after this line
                        current_vars = {}
                        for name, value in exec_locals.items():
                            if not name.startswith('_'):
                                try:
                                    # Get simple representation
                                    if isinstance(value, (int, float, str, bool)):
                                        current_vars[name] = {
                                            'value': str(value),
                                            'type': type(value).__name__
                                        }
                                    elif isinstance(value, (list, tuple, dict)):
                                        current_vars[name] = {
                                            'value': str(value)[:100] + ('...' if len(str(value)) > 100 else ''),
                                            'type': type(value).__name__
                                        }
                                    else:
                                        current_vars[name] = {
                                            'value': f"<{type(value).__name__} object>",
                                            'type': type(value).__name__
                                        }
                                except:
                                    current_vars[name] = {
                                        'value': '<cannot display>',
                                        'type': type(value).__name__
                                    }
                        
                        # Add to trace
                        trace.append({
                            'line': i,
                            'code': line,
                            'variables': current_vars.copy(),
                            'timestamp': time.time()
                        })
                        
                        # Update all variables
                        all_variables.update(current_vars)
                        
                    except Exception as line_error:
                        # If a line fails, add error to trace
                        trace.append({
                            'line': i,
                            'code': line,
                            'error': str(line_error),
                            'variables': {},
                            'timestamp': time.time()
                        })
                        raise line_error
            
            # Create summary
            summary = {
                'total_lines': len([l for l in lines if l.strip() and not l.strip().startswith('#')]),
                'variables_created': len(all_variables),
                'execution_steps': len(trace)
            }
            
            return {
                "output": output_buffer.getvalue(),
                "error": error_buffer.getvalue(),
                "trace": trace,
                "variables": all_variables,
                "summary": summary
            }
            
        except Exception as e:
            return {
                "output": output_buffer.getvalue(),
                "error": f"{error_buffer.getvalue()}\nExecution Error: {str(e)}",
                "trace": trace,
                "variables": all_variables,
                "summary": {
                    'total_lines': len(lines),
                    'variables_created': len(all_variables),
                    'execution_steps': len(trace),
                    'error_occurred': True
                }
            }
    
    def set_breakpoint(self, session_id: str, line_number: int):
        """Set a breakpoint at specific line"""
        if session_id not in self.breakpoints:
            self.breakpoints[session_id] = set()
        self.breakpoints[session_id].add(line_number)
        return {"status": "success", "line": line_number}
    
    def remove_breakpoint(self, session_id: str, line_number: int):
        """Remove breakpoint"""
        if session_id in self.breakpoints:
            self.breakpoints[session_id].discard(line_number)
        return {"status": "success", "line": line_number}
    
    def get_variable_value(self, session_id: str, variable_name: str):
        """Get current value of a variable"""
        if session_id in self.sessions:
            variables = self.sessions[session_id].get('variables', {})
            if variable_name in variables:
                return variables[variable_name]
        return {"error": f"Variable '{variable_name}' not found"}
    
    def step_execute(self, code: str, session_id: str):
        """Execute code step by step"""
        # For now, just execute normally and return step info
        result = self.debug_execute(code, session_id)
        
        if result['success'] and result['trace']:
            current_step = len(result['trace'])
            current_line = result['trace'][-1]['line'] if result['trace'] else 0
            
            return {
                "status": "step_completed",
                "current_line": current_line,
                "variables": result['variables'],
                "output": result['output'],
                "step_number": current_step
            }
        
        return {"status": "error", "message": "Step execution failed"}

# Global instance
simple_debugger = SimpleDebugger()