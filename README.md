# Advanced Coding Platform

A comprehensive web application for coding, analysis, optimization, collaboration, and AI-driven support tailored for data science and coding enthusiasts.

## Features

- **Real-time Code Editor**: Monaco Editor with Python syntax highlighting
- **Code Execution**: Execute Python code with real-time output
- **Smart Debugging**: Step-by-step debugging with breakpoints, variable inspection, and execution tracing
- **Complexity Analysis**: Advanced time and space complexity analysis with visualizations
- **AI Integration**: Intelligent code assistance and optimization suggestions using OpenAI GPT-4
- **Optimization Engine**: AI-powered code optimization recommendations
- **Performance Profiling**: Code performance analysis with memory usage tracking
- **User Authentication**: Secure login and registration system
- **Data Visualization**: Interactive charts showing analysis results
- **Collaboration**: Real-time multi-user coding sessions (coming soon)

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **MySQL**: Primary database for user data and analysis results
- **Socket.IO**: Real-time communication
- **OpenAI GPT-4**: AI-powered code analysis and suggestions
- **JWT**: Secure authentication
- **bcrypt**: Password hashing

### Frontend
- **React**: Modern UI framework
- **TypeScript**: Type-safe JavaScript
- **Monaco Editor**: VS Code-like code editor
- **Chart.js**: Data visualization
- **Tailwind CSS**: Utility-first CSS framework
- **Socket.IO Client**: Real-time communication

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- MySQL 8.0+
- OpenAI API Key

### Quick Start (Windows)

**Option 1: Automated Setup**
```bash
start_project.bat
```

**Option 2: With Docker Support (Recommended)**
1. Install Docker Desktop from https://www.docker.com/products/docker-desktop
2. Start Docker Desktop
3. Run setup script:
```bash
setup_docker.bat
```
4. Start the project:
```bash
start_project.bat
```

**Option 2: Manual Setup**

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   copy .env.example .env
   ```
   Edit `.env` file with your configurations:
   ```
   DB_HOST=localhost
   DB_NAME=coding_platform
   DB_USER=root
   DB_PASSWORD=your_password
   SECRET_KEY=your-super-secret-jwt-key
   OPENAI_API_KEY=sk-your-openai-api-key
   ```
   **Note:** The app uses JSON file storage by default, so MySQL is optional.

4. **Run the backend server**
   ```bash
   python run.py
   ```
   Server will start at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```
   Frontend will start at `http://localhost:5173`

## Usage

1. **Registration/Login**: Create an account or login to access all features
2. **Code Writing**: Use the Monaco editor to write Python code
3. **Code Execution**: Click "Run Code" to execute and see output
4. **Analysis**: Click "Analyze" to get complexity analysis with visualizations
5. **Debugging**: Use the Debug panel for step-by-step execution and variable inspection
6. **Optimization**: Get AI-powered optimization suggestions
7. **AI Chat**: Ask questions about your code using the AI assistant

### Debugging Features

- **Breakpoints**: Set breakpoints by clicking line numbers or using the debug panel
- **Step Execution**: Step through code line by line to understand execution flow
- **Variable Inspection**: View variable values at any point during execution
- **Execution Trace**: See complete execution history with variable states
- **Performance Profiling**: Analyze code performance and identify bottlenecks
- **Memory Analysis**: Track memory usage during code execution

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/profile` - Get user profile

### Code Execution
- `POST /api/execute` - Execute code
- `GET /api/execute/{execution_id}` - Get execution result

### Analysis
- `POST /api/analyze` - Analyze code complexity
- `POST /api/optimize` - Get optimization suggestions

### Debugging
- `POST /api/debug/execute` - Execute code with debugging
- `POST /api/debug/breakpoint` - Set/remove breakpoints
- `POST /api/debug/step` - Step through code execution
- `POST /api/debug/variable` - Inspect variable values
- `GET /api/debug/trace/{session_id}` - Get execution trace
- `POST /api/debug/performance` - Analyze code performance
- `POST /api/debug/memory` - Analyze memory usage

### AI
- `POST /api/ai/ask` - Ask AI questions
- `GET /api/ai/history` - Get conversation history

## Database Schema

The application uses MySQL with the following main tables:
- `users` - User accounts and profiles
- `sessions` - Collaboration sessions
- `code_executions` - Code execution history and results
- `ai_conversations` - AI chat history

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Troubleshooting

### Common Issues

1. **Backend won't start**
   - Check if Python 3.8+ is installed: `python --version`
   - Install dependencies: `pip install -r requirements.txt`
   - Check port 8000 is available

2. **Frontend won't start**
   - Check if Node.js 16+ is installed: `node --version`
   - Install dependencies: `npm install`
   - Check port 5173 is available

3. **OpenAI API not working**
   - The app falls back to free AI service automatically
   - To use OpenAI, get a valid API key starting with `sk-`

4. **Docker execution fails**
   - Docker Desktop is optional
   - App falls back to online execution automatically

5. **Debugging not working**
   - Debugging currently supports Python only
   - Ensure you're logged in to access debugging features
   - Check browser console for any JavaScript errors

### Health Check

Run the health check script to verify everything is working:
```bash
python health_check.py
```

## Support

For support and questions, please open an issue in the repository.