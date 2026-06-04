import ast
import sys
import io
import traceback
import json
from typing import Dict, List, Any, Optional
from contextlib import redirect_stdout, redirect_stderr
import uuid
import time
import threading

class CodeDebugger:
    def __init__(self):
        self.breakpoints = {}
        self.execution_state = {}
        self.step_mode = False
        self.current_line = 0
        self.variables = {}
        self.call_stack = []
        self.execution_trace = []
        self.trace_data = {}
        self.breakpoint_hit = False
        self.step_event = threading.Event()
    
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
    
    def debug_execute(self, code: str, language: str = "python", session_id: str = None) -> Dict[str, Any]:
        """Execute code with debugging capabilities"""
        if language != "python":
            return {"error": "Debugging currently only supports Python", "success": False}

        session_id = session_id or str(uuid.uuid4())

        try:
            # Parse code into AST to validate syntax
            ast.parse(code)

            # Execute with proper tracing
            result = self._execute_with_trace(code, session_id)

            return {
                "success": True,
                "session_id": session_id,
                "output": result.get("output", ""),
                "error": result.get("error", ""),
                "trace": self.execution_trace,
                "final_variables": self.variables.get(session_id, {}),
                "breakpoints_hit": result.get("breakpoints_hit", [])
            }

        except SyntaxError as e:
            return {
                "success": False,
                "error": f"Syntax Error: {str(e)}",
                "line": e.lineno,
                "column": e.offset
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Debug Error: {str(e)}",
                "traceback": traceback.format_exc()
            }
    
    def _trace_function(self, frame, event, arg):
        """Trace function for sys.settrace"""
        session_id = getattr(self, '_current_session', None)
        if not session_id:
            return self._trace_function

        filename = frame.f_code.co_filename
        line_number = frame.f_lineno

        # Only trace lines from the executed code (not standard library or built-ins)
        if event == 'line' and filename == '<string>':
            # Capture variables from local scope
            local_vars = frame.f_locals.copy()

            # Filter out built-ins and internal variables
            variables = {}
            for name, value in local_vars.items():
                if (not name.startswith('__') and
                    name not in ['self', 'cls'] and
                    not callable(value) and
                    not isinstance(value, type) and  # Skip classes
                    name not in ['time', 'json']):  # Skip imported modules
                    try:
                        variables[name] = {
                            'value': repr(value),
                            'type': type(value).__name__
                        }
                    except:
                        variables[name] = {'value': '<unrepresentable>', 'type': type(value).__name__}

            # Add to trace
            trace_entry = {
                'line': line_number,
                'filename': filename,
                'event': event,
                'variables': variables,
                'timestamp': time.time()
            }
            self.execution_trace.append(trace_entry)

            # Store variables for the session
            self.variables[session_id] = variables

            # Check for breakpoints
            if line_number in self.breakpoints.get(session_id, set()):
                self.breakpoint_hit = True
                print(f"BREAKPOINT HIT: Line {line_number} in {filename}")
                if variables:
                    print(f"Variables: {json.dumps(variables, indent=2)}")

                # In step mode, wait for user input
                if self.step_mode:
                    self.step_event.clear()
                    self.step_event.wait()

        return self._trace_function
    
    def _execute_with_trace(self, code: str, session_id: str) -> Dict[str, Any]:
        """Execute code with proper tracing using sys.settrace"""
        output_buffer = io.StringIO()
        error_buffer = io.StringIO()

        # Set current session for trace function
        self._current_session = session_id
        self.execution_trace = []
        self.breakpoint_hit = False

        # Prepare execution environment
        exec_globals = {
            '__builtins__': __builtins__,
            'time': time,
            'json': json
        }

        breakpoints_hit = []

        try:
            # Set trace function
            old_trace = sys.gettrace()
            sys.settrace(self._trace_function)

            with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
                exec(code, exec_globals)

            # Restore original trace
            sys.settrace(old_trace)

            # Store final variables from the last trace entry
            self.variables[session_id] = {}
            if self.execution_trace:
                # Get variables from last trace entry that has variables
                for entry in reversed(self.execution_trace):
                    if entry.get('variables'):
                        self.variables[session_id] = entry['variables']
                        break

            return {
                "output": output_buffer.getvalue(),
                "error": error_buffer.getvalue(),
                "breakpoints_hit": breakpoints_hit
            }

        except Exception as e:
            # Restore trace function even on error
            sys.settrace(old_trace)
            return {
                "output": output_buffer.getvalue(),
                "error": f"{error_buffer.getvalue()}\n{str(e)}",
                "breakpoints_hit": breakpoints_hit
            }
        finally:
            # Clean up
            if hasattr(self, '_current_session'):
                delattr(self, '_current_session')
    
    def step_execute(self, code: str, session_id: str, step_type: str = "over") -> Dict[str, Any]:
        """Execute code step by step with proper tracing"""
        if session_id not in self.execution_state:
            # Start new step execution
            self.execution_state[session_id] = {
                "line": 0,
                "completed": False,
                "step_mode": True
            }
            self.step_mode = True
            self.step_event.clear()

        current_state = self.execution_state[session_id]

        if current_state["completed"]:
            return {"status": "completed", "message": "Execution already completed"}

        # Execute with step mode enabled
        result = self.debug_execute(code, "python", session_id)

        # Find next line to step to
        lines = code.split('\n')
        next_line = current_state["line"] + 1

        if next_line > len(lines):
            self.execution_state[session_id]["completed"] = True
            return {"status": "completed", "message": "Execution completed"}

        # Get current line content and variables
        line_content = lines[next_line - 1] if next_line <= len(lines) else ""
        variables = {}

        # Find variables from trace at current line
        for trace_entry in reversed(self.execution_trace):
            if trace_entry['line'] == next_line:
                variables = trace_entry.get('variables', {})
                break

        self.execution_state[session_id]["line"] = next_line

        return {
            "status": "step_completed",
            "current_line": next_line,
            "line_content": line_content,
            "variables": variables,
            "output": result.get("output", ""),
            "error": result.get("error", ""),
            "breakpoint_hit": self.breakpoint_hit
        }
    
    def get_variable_value(self, session_id: str, variable_name: str, line_number: int = None) -> Dict[str, Any]:
        """Get value of a specific variable at a specific line"""
        if session_id not in self.variables and not self.execution_trace:
            return {"error": "Session not found"}

        if line_number:
            # Find variable at specific line from trace
            for trace_entry in reversed(self.execution_trace):
                if trace_entry['line'] == line_number and variable_name in trace_entry.get('variables', {}):
                    var_info = trace_entry['variables'][variable_name]
                    return {
                        "value": var_info['value'],
                        "type": var_info['type'],
                        "line": line_number
                    }
            return {"error": f"Variable '{variable_name}' not found at line {line_number}"}
        else:
            # Find latest value from trace
            for trace_entry in reversed(self.execution_trace):
                if variable_name in trace_entry.get('variables', {}):
                    var_info = trace_entry['variables'][variable_name]
                    return {
                        "value": var_info['value'],
                        "type": var_info['type'],
                        "line": trace_entry['line']
                    }

            return {"error": f"Variable '{variable_name}' not found"}
    
    def get_execution_trace(self, session_id: str) -> List[Dict[str, Any]]:
        """Get full execution trace for session"""
        return self.execution_trace
    
    def analyze_performance(self, code: str) -> Dict[str, Any]:
        """Analyze code performance with line-by-line timing"""
        import cProfile
        import pstats
        from io import StringIO

        # Profile the code
        profiler = cProfile.Profile()

        try:
            profiler.enable()
            exec(code)
            profiler.disable()

            # Get stats
            stats_stream = StringIO()
            stats = pstats.Stats(profiler, stream=stats_stream)
            stats.sort_stats('cumulative')
            stats.print_stats()

            return {
                "success": True,
                "profile_output": stats_stream.getvalue(),
                "total_calls": stats.total_calls,
                "total_time": stats.total_tt
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Performance analysis failed: {str(e)}",
                "traceback": traceback.format_exc()
            }
    
    def memory_analysis(self, code: str) -> Dict[str, Any]:
        """Analyze memory usage during execution"""
        try:
            import tracemalloc

            # Start tracing
            tracemalloc.start()

            # Execute code
            exec(code)

            # Get memory stats
            current, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()

            return {
                "success": True,
                "current_memory": current,
                "peak_memory": peak,
                "memory_mb": peak / 1024 / 1024
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Memory analysis failed: {str(e)}",
                "traceback": traceback.format_exc()
            }

# Global debugger instance
debugger = CodeDebugger()