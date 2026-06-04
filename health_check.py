#!/usr/bin/env python3
"""
Health check script for NeuralCode Platform
"""
import requests
import sys
import time

def check_backend():
    """Check if backend is running"""
    try:
        response = requests.get('http://localhost:8000/health', timeout=5)
        if response.status_code == 200:
            print("✅ Backend server is running")
            return True
        else:
            print(f"❌ Backend server returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Backend server is not running")
        return False
    except Exception as e:
        print(f"❌ Backend check failed: {e}")
        return False

def check_frontend():
    """Check if frontend is running"""
    try:
        response = requests.get('http://localhost:5173', timeout=5)
        if response.status_code == 200:
            print("✅ Frontend server is running")
            return True
        else:
            print(f"❌ Frontend server returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Frontend server is not running")
        return False
    except Exception as e:
        print(f"❌ Frontend check failed: {e}")
        return False

def main():
    print("🔍 NeuralCode Platform Health Check")
    print("=" * 40)
    
    backend_ok = check_backend()
    frontend_ok = check_frontend()
    
    print("\n📊 Summary:")
    if backend_ok and frontend_ok:
        print("✅ All services are running correctly!")
        print("🌐 Access the application at: http://localhost:5173")
        sys.exit(0)
    else:
        print("❌ Some services are not running")
        if not backend_ok:
            print("   - Start backend: cd backend && python run.py")
        if not frontend_ok:
            print("   - Start frontend: cd frontend && npm run dev")
        sys.exit(1)

if __name__ == "__main__":
    main()