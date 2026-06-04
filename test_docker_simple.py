import docker

try:
    client = docker.from_env()
    client.ping()
    print("SUCCESS: Docker is running and accessible")
    
    # Test simple container
    result = client.containers.run(
        'python:3.9-slim',
        'python -c "print(\'Hello from Docker!\')"',
        remove=True
    )
    print(f"SUCCESS: Docker execution test: {result.decode('utf-8').strip()}")
    
except Exception as e:
    print(f"ERROR: Docker error: {e}")
    print("Make sure Docker Desktop is running")