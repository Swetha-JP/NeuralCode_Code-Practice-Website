from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import socketio
import asyncio
import subprocess
import sys
import os
from typing import Optional, List, Dict
import uuid
import jwt
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()
from universal_analyzer import analyze_universal
from simple_database import db
from hybrid_ai_service import hybrid_ai_service as ai_service
from full_executor import full_executor
from enhanced_analyzer import analyzer as enhanced_analyzer
from memory_profiler_service import memory_profiler
from error_debugger import error_debugger
from simple_debugger import simple_debugger
try:
    from simple_docker_executor import simple_docker_executor as docker_executor
    print(f"Simple Docker executor loaded - Available: {docker_executor.available}")
except ImportError:
    print("Docker not available - using fallback execution")
    docker_executor = None
except Exception as e:
    print(f"Docker initialization failed: {e}")
    docker_executor = None
import time

app = FastAPI(title="Coding Platform API", version="1.0.0")

security = HTTPBearer()
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"

class UserRegister(BaseModel):
    email: str
    username: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class CodeExecuteRequest(BaseModel):
    code: str
    language: str = "python"
    input: str = ""

class SessionCreate(BaseModel):
    name: str

class AIQuestion(BaseModel):
    question: str
    code_context: Optional[str] = None

class DebugRequest(BaseModel):
    code: str
    language: str = "python"
    session_id: Optional[str] = None

class BreakpointRequest(BaseModel):
    session_id: str
    line_number: int
    action: str  # "set" or "remove"

class StepRequest(BaseModel):
    code: str
    session_id: str
    step_type: str = "over"  # "over", "into", "out"

class VariableRequest(BaseModel):
    session_id: str
    variable_name: str
    line_number: Optional[int] = None

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins=["http://localhost:5174"]
)

socket_app = socketio.ASGIApp(sio, app)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.get("/")
async def root():
    return {"message": "Coding Platform API"}

@app.get("/health")
async def health():
    system_resources = memory_profiler.get_system_resources()
    return {
        "status": "healthy",
        "system_resources": system_resources,
        "enhanced_features": {
            "radon_analysis": True,
            "memory_profiling": True,
            "real_time_collaboration": True,
            "debugging_support": True,
            "step_execution": True,
            "breakpoints": True,
            "variable_inspection": True
        }
    }

@app.get("/api/ai/status")
async def get_ai_status():
    return ai_service.get_status()

@app.get("/api/docker/status")
async def get_docker_status():
    if docker_executor:
        return {
            "available": docker_executor.available,
            "client": docker_executor.client is not None,
            "status": "Docker is available" if docker_executor.available else "Docker not available"
        }
    else:
        return {
            "available": False,
            "client": False,
            "status": "Docker executor not loaded"
        }

# Authentication Endpoints
@app.post("/api/auth/register")
async def register(user: UserRegister):
    try:
        user_id = db.create_user(user.email, user.username, user.password)
        return {"message": "User registered successfully", "user_id": user_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/auth/login")
async def login(user: UserLogin):
    authenticated_user = db.authenticate_user(user.email, user.password)
    if not authenticated_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token_data = {"sub": authenticated_user['id'], "exp": datetime.utcnow() + timedelta(hours=24)}
    token = jwt.encode(token_data, SECRET_KEY, algorithm=ALGORITHM)
    return {
        "access_token": token, 
        "token_type": "bearer",
        "user": {
            "id": authenticated_user['id'],
            "email": authenticated_user['email'],
            "username": authenticated_user['username']
        }
    }

@app.get("/api/auth/profile")
async def get_profile(user_id: str = Depends(get_current_user)):
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Code Execution Endpoints
@app.post("/api/execute")
async def execute_code_api(request: CodeExecuteRequest, user_id: str = Depends(get_current_user)):
    execution_id = str(uuid.uuid4())
    start_time = time.time()
    
    # Debug: Log the received code
    print(f"DEBUG: Executing code for user {user_id}")
    print(f"DEBUG: Language: {request.language}")
    print(f"DEBUG: Code length: {len(request.code)} characters")
    print(f"DEBUG: Code preview: {request.code[:100]}...")
    
    # Try Docker first
    result = None
    interactive_execution = False
    execution_method = "fallback"
    
    if docker_executor and docker_executor.available:
        print(f"DEBUG: Using Docker for {request.language} execution")
        docker_result = docker_executor.execute_interactive(request.code, request.language, request.input)
        print(f"DEBUG: Docker result - Success: {docker_result['success']}, Output length: {len(docker_result.get('output', ''))}")
        
        if docker_result["success"]:
            result = {
                'output': docker_result['output'],
                'error': docker_result.get('error', ''),
                'success': docker_result['success']
            }
            interactive_execution = docker_result.get('interactive', False)
            execution_method = "docker"
        else:
            print(f"DEBUG: Docker failed: {docker_result.get('error', 'Unknown error')}")
    else:
        print(f"DEBUG: Docker not available, using fallback")
    
    # Fallback to full executor if Docker failed or unavailable
    if not result:
        print(f"DEBUG: Using fallback executor for {request.language}")
        result = await full_executor.execute_code(request.code, request.language, request.input)
        execution_method = "fallback"
    
    print(f"DEBUG: Final execution method: {execution_method}")
    
    execution_time = int((time.time() - start_time) * 1000)
    complexity = analyze_universal(request.code, request.language)
    
    execution_data = {
        'id': execution_id,
        'user_id': user_id,
        'code': request.code,
        'language': request.language,
        'input_data': request.input,
        'output': result.get('output', ''),
        'error_message': result.get('error', ''),
        'execution_time': execution_time,
        'status': 'success' if result['success'] else 'error',
        'complexity_result': complexity,
        'interactive': interactive_execution
    }
    
    db.save_execution(execution_data)
    
    return {
        "execution_id": execution_id,
        "output": result['output'],
        "error": result.get('error', ''),
        "status": "success" if result['success'] else "error",
        "complexity": complexity,
        "execution_time": execution_time,
        "interactive": interactive_execution,
        "execution_method": execution_method
    }

@app.get("/api/execute/{execution_id}")
async def get_execution_result(execution_id: str, user_id: str = Depends(get_current_user)):
    result = db.get_execution(execution_id)
    if not result:
        raise HTTPException(status_code=404, detail="Execution result not found")
    return result

# Analysis Endpoints
@app.post("/api/analyze")
async def analyze_code_api(data: dict, user_id: str = Depends(get_current_user)):
    code = data.get("code", "")
    language = data.get("language", "python")
    complexity = analyze_universal(code, language)
    
    # Enhanced analysis for Python with radon
    if language == 'python':
        enhanced_analysis = enhanced_analyzer.analyze_with_radon(code, language)
        if enhanced_analysis and 'error' not in enhanced_analysis:
            complexity['quality_grade'] = enhanced_analysis.get('quality_grade', 'Unknown')
            complexity['cyclomatic_complexity'] = enhanced_analysis.get('cyclomatic_complexity', {})
    
    # Get AI explanation
    explanation = ai_service.explain_complexity(code, complexity)
    
    return {
        "analysis_id": str(uuid.uuid4()),
        "complexity": complexity,
        "ai_explanation": explanation
    }

@app.post("/api/optimize")
async def get_optimization_suggestions_endpoint(data: dict, user_id: str = Depends(get_current_user)):
    code = data.get("code", "")
    complexity_result = data.get("complexity_result")
    
    if not complexity_result:
        complexity_result = analyze_universal(code, 'python')
    
    # Enhanced analysis with radon if Python
    enhanced_analysis = enhanced_analyzer.analyze_with_radon(code, 'python')
    if enhanced_analysis and 'error' not in enhanced_analysis:
        complexity_result['quality_grade'] = enhanced_analysis.get('quality_grade', 'Unknown')
        complexity_result['maintainability'] = enhanced_analysis.get('maintainability_index', {})
    
    # Get AI-powered suggestions and optimized code
    result = ai_service.get_optimization_suggestions(code, complexity_result)
    
    return result

# Collaboration Endpoints
@app.post("/api/sessions")
async def create_session(session: SessionCreate, user_id: str = Depends(get_current_user)):
    session_id = db.create_session(session.name, user_id)
    return {
        "session_id": session_id,
        "name": session.name,
        "owner_id": user_id,
        "created_at": datetime.utcnow().isoformat(),
        "is_active": True
    }

@app.get("/api/sessions/{session_id}")
async def get_session_details(session_id: str, user_id: str = Depends(get_current_user)):
    session = db.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

# AI Endpoints
@app.post("/api/ai/ask")
async def ask_ai_question(question: AIQuestion, user_id: str = Depends(get_current_user)):
    response = ai_service.analyze_code_with_ai(
        question.code_context or "", 
        question.question
    )
    
    conversation_id = db.save_ai_conversation(
        user_id, None, question.question, response, question.code_context
    )
    
    return {
        "conversation_id": conversation_id,
        "question": question.question,
        "response": response,
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/ai/history")
async def get_ai_conversation_history(user_id: str = Depends(get_current_user)):
    conversations = db.get_ai_history(user_id)
    return {"conversations": conversations}

# Debugging Endpoints
@app.post("/api/debug/execute")
async def debug_execute_code(request: DebugRequest, user_id: str = Depends(get_current_user)):
    """Debug code and provide simple error explanations with fixes"""
    result = error_debugger.debug_and_fix(request.code)
    
    # Add session ID for consistency
    result['session_id'] = request.session_id or str(uuid.uuid4())
    
    # Save debug session to database
    debug_data = {
        'id': result['session_id'],
        'user_id': user_id,
        'code': request.code,
        'language': 'python',
        'result': result,
        'fixed_code': result.get('fixed_code', request.code)
    }
    db.save_debug_session(debug_data)
    
    return result

@app.post("/api/debug/breakpoint")
async def manage_breakpoint(request: BreakpointRequest, user_id: str = Depends(get_current_user)):
    """Set or remove breakpoints"""
    if request.action == "set":
        result = simple_debugger.set_breakpoint(request.session_id, request.line_number)
    elif request.action == "remove":
        result = simple_debugger.remove_breakpoint(request.session_id, request.line_number)
    else:
        return {"error": "Invalid action. Use 'set' or 'remove'"}
    
    return result

@app.post("/api/debug/step")
async def step_execute(request: StepRequest, user_id: str = Depends(get_current_user)):
    """Execute code step by step"""
    result = simple_debugger.step_execute(
        request.code,
        request.session_id
    )
    return result

@app.post("/api/debug/variable")
async def get_variable_value(request: VariableRequest, user_id: str = Depends(get_current_user)):
    """Get variable value"""
    result = simple_debugger.get_variable_value(
        request.session_id,
        request.variable_name
    )
    return result

@app.get("/api/debug/trace/{session_id}")
async def get_execution_trace(session_id: str, user_id: str = Depends(get_current_user)):
    """Get execution trace for debugging session"""
    # Get from database
    debug_session = db.get_debug_session(session_id)
    if debug_session:
        return {"session_id": session_id, "trace": debug_session.get('trace', [])}
    return {"session_id": session_id, "trace": []}

@app.post("/api/debug/performance")
async def analyze_performance(data: dict, user_id: str = Depends(get_current_user)):
    """Analyze code performance with profiling"""
    code = data.get("code", "")
    result = debugger.analyze_performance(code)
    return result

@app.post("/api/debug/memory")
async def analyze_memory(data: dict, user_id: str = Depends(get_current_user)):
    """Analyze memory usage during execution"""
    code = data.get("code", "")
    result = debugger.memory_analysis(code)
    return result

# Socket.IO Events
@sio.event
async def connect(sid, environ):
    print(f"Client connected: {sid}")

@sio.event
async def disconnect(sid):
    print(f"Client disconnected: {sid}")

@sio.event
async def join_session(sid, data):
    session_id = data.get('session_id')
    await sio.enter_room(sid, session_id)
    await sio.emit('user_joined', {'user_id': data.get('user_id')}, room=session_id)

@sio.event
async def leave_session(sid, data):
    session_id = data.get('session_id')
    await sio.leave_room(sid, session_id)
    await sio.emit('user_left', {'user_id': data.get('user_id')}, room=session_id)

@sio.event
async def code_change(sid, data):
    session_id = data.get('session_id')
    await sio.emit('code_updated', {
        'code': data.get('code'),
        'user_id': data.get('user_id'),
        'timestamp': datetime.utcnow().isoformat()
    }, room=session_id, skip_sid=sid)

@sio.event
async def execute_code(sid, data):
    code = data.get('code', '')
    language = data.get('language', 'python')
    input_data = data.get('input', '')

    execution_id = str(uuid.uuid4())
    start_time = time.time()

    try:
        result = await full_executor.execute_code(code, language, input_data)
        execution_time = int((time.time() - start_time) * 1000)
        complexity = analyze_universal(code, language)

        await sio.emit('code_output', {
            'output': result['output'],
            'error': result.get('error', ''),
            'status': 'success' if result['success'] else 'error',
            'complexity': complexity,
            'execution_id': execution_id,
            'execution_time': execution_time
        }, to=sid)

    except Exception as e:
        await sio.emit('code_output', {
            'output': '',
            'error': str(e),
            'status': 'error'
        }, to=sid)

@sio.event
async def debug_session(sid, data):
    """Handle real-time debugging session"""
    session_id = data.get('session_id')
    action = data.get('action')  # 'start', 'step', 'continue', 'stop'
    
    if action == 'start':
        await sio.enter_room(sid, f"debug_{session_id}")
        await sio.emit('debug_started', {'session_id': session_id}, to=sid)
    
    elif action == 'step':
        code = data.get('code', '')
        step_type = data.get('step_type', 'over')
        
        result = simple_debugger.step_execute(code, session_id)
        
        await sio.emit('debug_step', {
            'session_id': session_id,
            'result': result
        }, room=f"debug_{session_id}")
    
    elif action == 'breakpoint':
        line_number = data.get('line_number')
        bp_action = data.get('bp_action', 'set')
        
        if bp_action == 'set':
            result = simple_debugger.set_breakpoint(session_id, line_number)
        else:
            result = simple_debugger.remove_breakpoint(session_id, line_number)
        
        await sio.emit('breakpoint_updated', {
            'session_id': session_id,
            'line_number': line_number,
            'action': bp_action,
            'result': result
        }, room=f"debug_{session_id}")