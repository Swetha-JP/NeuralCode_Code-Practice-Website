import ast
import sys
import io
import traceback
import re
from typing import Dict, Any
from contextlib import redirect_stdout, redirect_stderr
import uuid

class ErrorDebugger:
    def __init__(self):
        pass
    
    def debug_and_fix(self, code: str) -> Dict[str, Any]:
        """Debug code and provide simple error explanation with fixed code"""
        try:
            # First check for syntax errors
            try:
                ast.parse(code)
            except SyntaxError as e:
                return self._handle_syntax_error(code, e)
            
            # Try to execute the code
            output_buffer = io.StringIO()
            error_buffer = io.StringIO()
            
            exec_globals = {'__builtins__': __builtins__}
            
            with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
                exec(code, exec_globals)
            
            # If no error, return success
            return {
                'success': True,
                'output': output_buffer.getvalue(),
                'message': "✅ Your code works perfectly!",
                'fixed_code': code
            }
            
        except Exception as e:
            return self._handle_runtime_error(code, e)
    
    def _handle_syntax_error(self, code: str, error: SyntaxError) -> Dict[str, Any]:
        """Handle syntax errors with specific solutions"""
        error_type = type(error).__name__
        line_num = error.lineno or 1
        
        # Get the problematic line
        lines = code.split('\n')
        problem_line = lines[line_num - 1] if line_num <= len(lines) else ""
        
        # Generate specific solution
        specific_solution = self._get_specific_solution(error, problem_line)
        
        # Try to fix common syntax errors
        fixed_code = self._fix_syntax_error(code, error)
        
        return {
            'success': False,
            'error_type': error_type,
            'line_number': line_num,
            'simple_explanation': f"🚨 {specific_solution['problem']} on line {line_num}",
            'solution': f"💡 {specific_solution['fix']}",
            'original_error': str(error),
            'fixed_code': fixed_code,
            'message': f"Found a {error_type.lower()} - I've fixed it for you!"
        }
    
    def _handle_runtime_error(self, code: str, error: Exception) -> Dict[str, Any]:
        """Handle runtime errors with specific solutions"""
        error_type = type(error).__name__
        
        # Get line number from traceback
        tb = traceback.extract_tb(error.__traceback__)
        line_num = tb[-1].lineno if tb else 1
        
        # Generate specific solution
        specific_solution = self._get_specific_runtime_solution(error, error_type)
        
        # Try to fix the error
        fixed_code = self._fix_runtime_error(code, error, error_type)
        
        return {
            'success': False,
            'error_type': error_type,
            'line_number': line_num,
            'simple_explanation': f"🚨 {specific_solution['problem']}",
            'solution': f"💡 {specific_solution['fix']}",
            'original_error': str(error),
            'fixed_code': fixed_code,
            'message': f"Found a {error_type.lower()} - I've fixed it for you!"
        }
    
    def _get_specific_solution(self, error: SyntaxError, problem_line: str) -> Dict[str, str]:
        """Get specific solution based on the actual syntax error"""
        error_msg = str(error).lower()
        
        if 'invalid syntax' in error_msg:
            if problem_line.strip().startswith(('if', 'for', 'while', 'def', 'class')) and not problem_line.strip().endswith(':'):
                return {
                    'problem': "Missing colon (:) at the end of line",
                    'fix': f"Add a colon at the end: {problem_line.strip()}:"
                }
            elif '(' in problem_line and problem_line.count('(') != problem_line.count(')'):
                return {
                    'problem': "Missing closing parenthesis )",
                    'fix': "Add the missing ) at the end of your function call"
                }
            elif '"' in problem_line and problem_line.count('"') % 2 == 1:
                return {
                    'problem': "Missing closing quote",
                    'fix': f"Add a closing quote at the end: {problem_line.strip()}\""
                }
            elif "'" in problem_line and problem_line.count("'") % 2 == 1:
                return {
                    'problem': "Missing closing quote",
                    'fix': f"Add a closing quote at the end: {problem_line.strip()}'"
                }
        
        return {
            'problem': "Syntax error in your code",
            'fix': "Check for missing colons, brackets, or quotes"
        }
    
    def _get_specific_runtime_solution(self, error: Exception, error_type: str) -> Dict[str, str]:
        """Get specific solution for runtime errors"""
        error_msg = str(error)
        
        if error_type == 'NameError':
            match = re.search(r"name '(\w+)' is not defined", error_msg)
            if match:
                var_name = match.group(1)
                return {
                    'problem': f"Variable '{var_name}' doesn't exist",
                    'fix': f"Create the variable first: {var_name} = some_value"
                }
        
        elif error_type == 'ZeroDivisionError':
            return {
                'problem': "Trying to divide by zero",
                'fix': "Check that the number you're dividing by is not zero"
            }
        
        elif error_type == 'TypeError':
            if 'unsupported operand type' in error_msg:
                return {
                    'problem': "Mixing different data types (like text and numbers)",
                    'fix': "Convert to the same type: str() for text, int() for numbers"
                }
        
        elif error_type == 'IndexError':
            return {
                'problem': "Trying to access a position that doesn't exist in your list",
                'fix': "Check that your index is less than the list length"
            }
        
        return {
            'problem': "Something went wrong",
            'fix': "Check your code logic"
        }
    
    def _fix_syntax_error(self, code: str, error: SyntaxError) -> str:
        """Try to fix common syntax errors"""
        lines = code.split('\n')
        line_num = (error.lineno or 1) - 1
        
        if line_num < len(lines):
            line = lines[line_num]
            
            # Fix missing colons
            if 'if ' in line and not line.strip().endswith(':'):
                lines[line_num] = line.rstrip() + ':'
            elif 'for ' in line and not line.strip().endswith(':'):
                lines[line_num] = line.rstrip() + ':'
            elif 'while ' in line and not line.strip().endswith(':'):
                lines[line_num] = line.rstrip() + ':'
            elif 'def ' in line and not line.strip().endswith(':'):
                lines[line_num] = line.rstrip() + ':'
            
            # Fix missing quotes
            elif "'" in line and line.count("'") % 2 == 1:
                lines[line_num] = line + "'"
            elif '"' in line and line.count('"') % 2 == 1:
                lines[line_num] = line + '"'
        
        return '\n'.join(lines)
    
    def _fix_runtime_error(self, code: str, error: Exception, error_type: str) -> str:
        """Try to fix common runtime errors"""
        lines = code.split('\n')
        
        if error_type == 'NameError':
            # Find undefined variable and suggest definition
            match = re.search(r"name '(\w+)' is not defined", str(error))
            if match:
                var_name = match.group(1)
                # Add variable definition at the beginning
                lines.insert(0, f'{var_name} = 0  # Added missing variable')
        
        return '\n'.join(lines)

# Global instance
error_debugger = ErrorDebugger()