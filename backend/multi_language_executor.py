import asyncio
import subprocess
import sys
import os
import uuid
from typing import Dict

class MultiLanguageExecutor:
    def __init__(self):
        self.language_configs = {
            'python': {
                'extension': '.py',
                'command': [sys.executable],
                'compile': False
            },
            'javascript': {
                'extension': '.js',
                'command': ['node'],
                'compile': False
            },
            'typescript': {
                'extension': '.ts',
                'command': ['npx', 'ts-node'],
                'compile': False
            },
            'java': {
                'extension': '.java',
                'command': ['java'],
                'compile': True,
                'compile_command': ['javac']
            },
            'cpp': {
                'extension': '.cpp',
                'command': ['./program.exe'],
                'compile': True,
                'compile_command': ['g++', '-o', 'program.exe'],
                'alt_compile_command': ['cl', '/Fe:program.exe']
            },
            'csharp': {
                'extension': '.cs',
                'command': ['dotnet', 'run'],
                'compile': False
            },
            'go': {
                'extension': '.go',
                'command': ['go', 'run'],
                'compile': False
            },
            'rust': {
                'extension': '.rs',
                'command': ['./program.exe'],
                'compile': True,
                'compile_command': ['rustc', '-o', 'program.exe']
            },
            'php': {
                'extension': '.php',
                'command': ['php'],
                'compile': False
            },
            'ruby': {
                'extension': '.rb',
                'command': ['ruby'],
                'compile': False
            }
        }

    async def execute_code(self, code: str, language: str, input_data: str = "") -> Dict:
        if language not in self.language_configs:
            return {
                'output': '',
                'error': f'Language {language} not supported',
                'success': False
            }

        config = self.language_configs[language]
        temp_id = str(uuid.uuid4())
        
        try:
            # Handle Java class name extraction
            if language == 'java':
                return await self._execute_java(code, input_data, temp_id)
            
            # Create temp file
            temp_file = f"temp_{temp_id}{config['extension']}"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(code)

            # Compile if needed
            if config.get('compile'):
                compile_result = await self._compile_code(temp_file, config, temp_id)
                if not compile_result['success']:
                    return compile_result

            # Execute
            cmd = config['command'].copy()
            if not config.get('compile'):
                cmd.append(temp_file)

            result = await self._run_process(cmd, input_data)
            
            # Cleanup
            self._cleanup_files(temp_file, config, temp_id)
            
            return result

        except Exception as e:
            return {
                'output': '',
                'error': str(e),
                'success': False
            }

    async def _execute_java(self, code: str, input_data: str, temp_id: str) -> Dict:
        try:
            # Extract class name
            import re
            class_match = re.search(r'public\s+class\s+(\w+)', code)
            class_name = class_match.group(1) if class_match else 'Main'
            
            # Create Java file with proper name
            java_file = f"{class_name}.java"
            with open(java_file, 'w', encoding='utf-8') as f:
                f.write(code)

            # Compile
            compile_process = await asyncio.create_subprocess_exec(
                'javac', java_file,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            compile_stdout, compile_stderr = await compile_process.communicate()

            if compile_process.returncode != 0:
                os.remove(java_file)
                return {
                    'output': '',
                    'error': compile_stderr.decode('utf-8', errors='replace'),
                    'success': False
                }

            # Execute
            result = await self._run_process(['java', class_name], input_data)
            
            # Cleanup
            try:
                os.remove(java_file)
                os.remove(f"{class_name}.class")
            except:
                pass
                
            return result

        except Exception as e:
            return {
                'output': '',
                'error': str(e),
                'success': False
            }

    async def _compile_code(self, source_file: str, config: Dict, temp_id: str) -> Dict:
        # Try primary compiler first
        try:
            cmd = config['compile_command'].copy()
            cmd.append(source_file)
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()

            if process.returncode != 0:
                return {
                    'output': '',
                    'error': stderr.decode('utf-8', errors='replace'),
                    'success': False
                }
            
            return {'success': True}

        except FileNotFoundError:
            # Try alternative compiler if available
            if 'alt_compile_command' in config:
                try:
                    alt_cmd = config['alt_compile_command'].copy()
                    alt_cmd.append(source_file)
                    
                    process = await asyncio.create_subprocess_exec(
                        *alt_cmd,
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE
                    )
                    stdout, stderr = await process.communicate()

                    if process.returncode != 0:
                        return {
                            'output': '',
                            'error': stderr.decode('utf-8', errors='replace'),
                            'success': False
                        }
                    
                    return {'success': True}
                    
                except FileNotFoundError:
                    pass
            
            # No compiler found
            compiler = config['compile_command'][0]
            install_msg = self._get_install_message(compiler)
            return {
                'output': '',
                'error': f'No C++ compiler found. {install_msg}',
                'success': False
            }
        except Exception as e:
            return {
                'output': '',
                'error': f'Compilation failed: {str(e)}',
                'success': False
            }

    async def _run_process(self, cmd: list, input_data: str) -> Dict:
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdin=asyncio.subprocess.PIPE if input_data else None,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate(
                input=input_data.encode() if input_data else None
            )

            output = stdout.decode('utf-8', errors='replace')
            error = stderr.decode('utf-8', errors='replace')

            return {
                'output': output,
                'error': error,
                'success': process.returncode == 0
            }

        except FileNotFoundError:
            runtime_name = cmd[0]
            install_msg = self._get_install_message(runtime_name)
            return {
                'output': '',
                'error': f'{runtime_name} not found. {install_msg}',
                'success': False
            }
        except Exception as e:
            return {
                'output': '',
                'error': str(e),
                'success': False
            }
    
    def _get_install_message(self, runtime: str) -> str:
        install_messages = {
            'node': 'Install Node.js from https://nodejs.org/',
            'npx': 'Install Node.js and TypeScript: npm install -g typescript',
            'javac': 'Install Java JDK from https://www.oracle.com/java/technologies/downloads/',
            'java': 'Install Java JDK from https://www.oracle.com/java/technologies/downloads/',
            'g++': 'Install MinGW-w64 from https://www.mingw-w64.org/ or Visual Studio Build Tools with C++ workload',
            'dotnet': 'Install .NET SDK from https://dotnet.microsoft.com/download',
            'go': 'Install Go from https://golang.org/dl/',
            'rustc': 'Install Rust from https://rustup.rs/',
            'php': 'Install PHP from https://www.php.net/downloads',
            'ruby': 'Install Ruby from https://rubyinstaller.org/'
        }
        return install_messages.get(runtime, f'Please install {runtime}')

    def _cleanup_files(self, temp_file: str, config: Dict, temp_id: str):
        try:
            os.remove(temp_file)
            if config.get('compile'):
                try:
                    os.remove('program.exe')
                except:
                    pass
        except:
            pass

# Create executor instance
multi_executor = MultiLanguageExecutor()