# Python Code Execution Service

A secure Flask-based API service that executes Python scripts in a sandboxed environment using nsjail. The service takes Python scripts as input and returns the result of the `main()` function execution.

## Features

- **Secure Execution**: Uses nsjail for sandboxed execution with resource limits
- **Input Validation**: Validates scripts for syntax and security
- **Resource Limits**: CPU, memory, and file size restrictions
- **Library Support**: Access to basic libraries like `os`, `pandas`, and `numpy`
- **Docker Ready**: Lightweight containerized service
- **Health Checks**: Built-in health monitoring

## Security Features

- **nsjail Sandboxing**: Process isolation and resource limits
- **Seccomp Filtering**: System call filtering
- **Non-root Execution**: Runs as unprivileged user
- **Input Validation**: AST-based script validation
- **Dangerous Operation Detection**: Blocks potentially harmful operations

## API Endpoints

### POST /execute

Executes a Python script and returns the result of the `main()` function.

**Request Body:**
```json
{
  "script": "def main(): return {'hello': 'world'}"
}
```

**Response:**
```json
{
  "result": {"hello": "world"},
  "stdout": "Hello from stdout\n"
}
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "python-executor"
}
```

## Requirements

- Scripts must contain a `main()` function
- The `main()` function must return JSON-serializable data
- Scripts cannot use dangerous operations (subprocess, eval, exec, etc.)

## Quick Start

### Local Development

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd python-executor-service
   ```

2. **Build and run with Docker:**
   ```bash
   docker build -t python-executor .
   docker run -p 8080:8080 python-executor
   ```

3. **Test the service:**
   ```bash
   curl -X POST http://localhost:8080/execute \
     -H "Content-Type: application/json" \
     -d '{
       "script": "def main(): return {\"message\": \"Hello, World!\", \"timestamp\": 1234567890}"
     }'
   ```

### Google Cloud Run Deployment

1. **Build and push to Google Container Registry:**
   ```bash
   gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/python-executor
   ```

2. **Deploy to Cloud Run:**
   ```bash
   gcloud run deploy python-executor \
     --image gcr.io/YOUR_PROJECT_ID/python-executor \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --port 8080
   ```

3. **Test the deployed service:**
   ```bash
   curl -X POST https://YOUR_SERVICE_URL/execute \
     -H "Content-Type: application/json" \
     -d '{
       "script": "import pandas as pd; import numpy as np; def main(): return {\"data\": [1, 2, 3, 4, 5], \"mean\": float(np.mean([1, 2, 3, 4, 5]))}"
     }'
   ```

## Example Scripts

### Basic Example
```python
def main():
    return {"message": "Hello from Python!", "status": "success"}
```

### Using Pandas and NumPy
```python
import pandas as pd
import numpy as np

def main():
    # Create a simple DataFrame
    data = {'name': ['Alice', 'Bob', 'Charlie'], 'age': [25, 30, 35]}
    df = pd.DataFrame(data)
    
    # Calculate some statistics
    mean_age = float(df['age'].mean())
    std_age = float(df['age'].std())
    
    return {
        "data": data,
        "statistics": {
            "mean_age": mean_age,
            "std_age": std_age,
            "count": len(df)
        }
    }
```

### File System Operations (Safe)
```python
import os

def main():
    # Get current working directory
    cwd = os.getcwd()
    
    # List files in current directory
    files = os.listdir('.')
    
    return {
        "current_directory": cwd,
        "files": files[:10]  # Limit to first 10 files
    }
```

## Error Handling

The service returns appropriate error messages for various scenarios:

- **Missing main() function**: `"Script must contain a function named 'main()'"`
- **Syntax errors**: `"Script has syntax errors: ..."`
- **Dangerous operations**: `"Script contains potentially dangerous operation: ..."`
- **Execution timeouts**: `"Script execution timed out"`
- **Memory limits**: `"Script exceeded memory limits"`

## Resource Limits

- **CPU Time**: 10 seconds
- **Memory**: 512MB
- **File Size**: 10MB
- **Execution Time**: 30 seconds
- **File Descriptors**: 64

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Flask API     │───▶│   nsjail        │───▶│   Python Script │
│   (Port 8080)   │    │   Sandbox       │    │   Execution     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Input         │    │   Resource      │    │   Result        │
│   Validation    │    │   Limits        │    │   Capture       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Development

### Project Structure
```
.
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── Dockerfile         # Container configuration
├── nsjail.cfg         # nsjail security configuration
└── README.md          # This file
```

### Testing

Test the service with various scripts:

```bash
# Test basic functionality
curl -X POST http://localhost:8080/execute \
  -H "Content-Type: application/json" \
  -d '{"script": "def main(): return {\"test\": \"passed\"}"}'

# Test with pandas/numpy
curl -X POST http://localhost:8080/execute \
  -H "Content-Type: application/json" \
  -d '{"script": "import numpy as np; def main(): return {\"array\": np.array([1,2,3]).tolist()}"}'

# Test error handling
curl -X POST http://localhost:8080/execute \
  -H "Content-Type: application/json" \
  -d '{"script": "def main(): return 1/0"}'
```

## Security Considerations

- All scripts run in isolated nsjail containers
- System calls are filtered using seccomp
- Resource usage is strictly limited
- Dangerous operations are blocked at the AST level
- No network access from within the sandbox
- Temporary files are automatically cleaned up

## Monitoring

The service includes health checks and logging:

```bash
# Check service health
curl http://localhost:8080/health

# View logs
docker logs <container-id>
```

## Troubleshooting

### Common Issues

1. **nsjail not found**: Ensure nsjail is properly installed in the container
2. **Permission denied**: Check that the service runs as the correct user
3. **Timeout errors**: Scripts may be too computationally intensive
4. **Memory errors**: Scripts may be using too much memory

### Debug Mode

For debugging, you can run the container with additional logging:

```bash
docker run -p 8080:8080 -e FLASK_ENV=development python-executor
```

## License

This project is licensed under the MIT License. 