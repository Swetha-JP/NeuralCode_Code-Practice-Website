import uvicorn
import os

if __name__ == "__main__":
    # Set environment variables for development
    os.environ.setdefault('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    print("Starting NeuralCode Backend Server (Copy)...")
    print("Server will be available at: http://localhost:8001")
    print("API Documentation: http://localhost:8001/docs")
    print("Health Check: http://localhost:8001/health")
    
    uvicorn.run(
        "main:socket_app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )