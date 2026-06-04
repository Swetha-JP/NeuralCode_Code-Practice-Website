import subprocess
import tempfile
import os
import uuid
from typing import Dict, Any

class SimpleDockerExecutor:
    def __init__(self):
        self.docker_cmd = 'docker'
        self.available = self._check_docker()
    
    def _check_docker(self):
        """Check if Docker is available using command line"""
        docker_paths = [
            'docker',
            'C:\\Program Files\\Docker\\Docker\\resources\\bin\\docker.exe',
            'C:\\Program Files\\Docker\\Docker\\Docker Desktop.exe',
            os.path.expanduser('~\\AppData\\Local\\Programs\\Docker\\Docker\\resources\\bin\\docker.exe')
        ]
        
        for docker_path in docker_paths:
            try:
                result = subprocess.run([docker_path, '--version'], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print(f"Docker CLI found at: {docker_path}")
                    self.docker_cmd = docker_path
                    return True
            except Exception:
                continue
        
        print("Docker CLI not found in common paths")
        return False
    
    def execute_interactive(self, code: str, language: str, user_input: str = None) -> Dict[str, Any]:
        """Execute code using Docker CLI"""
        if not self.available:
            return {
                'success': False,
                'output': 'Docker not available',
                'error': 'Docker unavailable',
                'interactive': False
            }
        
        containers = {
            'python': 'python:3.9-slim',
            'javascript': 'node:16-slim',
            'java': 'openjdk:11-slim',
            'cpp': 'gcc:latest',
            'c': 'gcc:latest',
            'go': 'golang:alpine'
        }
        
        if language not in containers:
            return {
                'success': False,
                'output': f'{language} not supported',
                'error': 'Unsupported language',
                'interactive': False
            }
        
        try:
            return self._execute_with_cli(code, language, containers[language], user_input)
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': str(e),
                'interactive': False
            }
    
    def _execute_with_cli(self, code: str, language: str, image: str, user_input: str = None) -> Dict[str, Any]:
        """Execute using Docker CLI"""
        try:
            # Create temp directory
            with tempfile.TemporaryDirectory() as temp_dir:
                # Write code to file
                filename = self._get_filename(language)
                file_path = os.path.join(temp_dir, filename)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(code)
                
                # Check if interactive and provide input
                if self._needs_input(code, language):
                    # Create input file
                    input_file = os.path.join(temp_dir, 'input.txt')
                    
                    # Use user input if provided, otherwise use sample input
                    if user_input and user_input.strip():
                        input_data = user_input
                    else:
                        input_data = self._get_sample_input(code, language)
                    
                    with open(input_file, 'w') as f:
                        f.write(input_data)
                    
                    command = self._get_command(language, filename) + " < input.txt"
                else:
                    command = self._get_command(language, filename)
                
                # Run Docker container
                docker_cmd = [
                    self.docker_cmd, 'run', '--rm',
                    '-v', f'{temp_dir}:/app',
                    '-w', '/app',
                    '--memory=256m',
                    image,
                    'sh', '-c', command
                ]
                
                result = subprocess.run(
                    docker_cmd,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                return {
                    'success': result.returncode == 0,
                    'output': result.stdout,
                    'error': result.stderr,
                    'interactive': self._needs_input(code, language)
                }
                
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'output': '',
                'error': 'Execution timeout',
                'interactive': False
            }
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': str(e),
                'interactive': False
            }
    
    def _needs_input(self, code: str, language: str) -> bool:
        """Check if code requires user input"""
        input_patterns = {
            'cpp': ['cin >>', 'getline(', 'scanf('],
            'c': ['scanf(', 'getchar(', 'gets('],
            'python': ['input(', 'raw_input('],
            'java': ['Scanner', '.nextInt(', '.nextLine(', '.next('],
            'javascript': ['prompt(', 'readline('],
            'go': ['fmt.Scan', 'bufio.NewReader'],
            'rust': ['stdin().read_line', 'io::stdin()'],
            'csharp': ['Console.ReadLine', 'Console.Read']
        }
        
        patterns = input_patterns.get(language, [])
        return any(pattern in code for pattern in patterns)
    
    def _get_sample_input(self, code: str, language: str) -> str:
        """Get appropriate sample input based on code content"""
        code_lower = code.lower()
        
        # Pattern search programs
        if any(word in code_lower for word in ['pattern', 'search', 'find', 'naive']):
            return "hello world\nworld\n"
        
        # Array/list programs
        elif any(word in code_lower for word in ['array', 'list', 'sort', 'bubble', 'merge']):
            return "5\n3 1 4 1 5\n"
        
        # Math programs
        elif any(word in code_lower for word in ['fibonacci', 'prime', 'factorial']):
            return "10\n"
        
        # Calculator programs
        elif any(word in code_lower for word in ['calculator', 'add', 'subtract', 'multiply']):
            return "15\n25\n"
        
        # Java Scanner programs
        elif language == 'java' and any(word in code_lower for word in ['scanner', 'nextint', 'nextline']):
            if 'nextint' in code_lower:
                return "42\n"
            else:
                return "Hello Java\n"
        
        # String programs
        elif any(word in code_lower for word in ['string', 'reverse', 'palindrome']):
            return "hello\n"
        
        # Default input
        else:
            if language == 'java':
                return "42\n"
            elif language in ['cpp', 'c']:
                return "hello world\nworld\n"
            elif language == 'python':
                return "Hello World\n"
            elif language == 'javascript':
                return "25\n"
            elif language == 'go':
                return "hello\n"
            else:
                return "test input\n"
    
    def _get_filename(self, language: str) -> str:
        filenames = {
            'python': 'code.py',
            'javascript': 'code.js',
            'java': 'Code.java',
            'cpp': 'code.cpp',
            'c': 'code.c',
            'go': 'code.go'
        }
        return filenames.get(language, 'code.txt')
    
    def _get_command(self, language: str, filename: str) -> str:
        commands = {
            'python': f'python {filename}',
            'javascript': f'node {filename}',
            'java': f'javac {filename} && java Code',
            'cpp': f'g++ -o code {filename} && ./code',
            'c': f'gcc -o code {filename} && ./code',
            'go': f'go run {filename}'
        }
        return commands.get(language, f'cat {filename}')
    
    def pull_images(self):
        """Pull all required Docker images"""
        if not self.available:
            return False
        
        images = [
            'python:3.9-slim',
            'node:16-slim', 
            'openjdk:11-slim',
            'gcc:latest',
            'golang:alpine'
        ]
        
        for image in images:
            try:
                subprocess.run([self.docker_cmd, 'pull', image], 
                             capture_output=True, timeout=300)
                print(f"Pulled {image}")
            except Exception as e:
                print(f"Failed to pull {image}: {e}")
        
        return True

# Create simple Docker executor
simple_docker_executor = SimpleDockerExecutor()