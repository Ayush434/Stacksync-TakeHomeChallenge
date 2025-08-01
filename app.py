from flask import Flask, request, jsonify
import subprocess
import tempfile
import os
import json
import ast
import re
from typing import Dict, Any, Tuple
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

def validate_script(script: str) -> Tuple[bool, str]:
    """
    Validate that the script contains a main() function and returns JSON.
    """
    try:
        # Parse the script to check for syntax errors
        tree = ast.parse(script)
        
        # Check if main function exists
        has_main = False
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == 'main':
                has_main = True
                break
        
        if not has_main:
            return False, "Script must contain a function named 'main()'"
        
        # Basic check for potential dangerous imports/operations
        dangerous_patterns = [
            r'import\s+subprocess',
            r'import\s+os\s*\.\s*',
            r'__import__',
            r'eval\s*\(',
            r'exec\s*\(',
            r'open\s*\(',
            r'file\s*\(',
            r'input\s*\(',
            r'raw_input\s*\(',
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, script, re.IGNORECASE):
                return False, f"Script contains potentially dangerous operation: {pattern}"
        
        return True, "Script validation passed"
        
    except SyntaxError as e:
        return False, f"Script has syntax errors: {str(e)}"
    except Exception as e:
        return False, f"Script validation failed: {str(e)}"

def create_safe_script(script: str) -> str:
    """
    Wrap the script in a safe execution environment.
    """
    safe_wrapper = f"""
import sys
import io
import contextlib
import json
import traceback

# Capture stdout
stdout_capture = io.StringIO()

try:
    with contextlib.redirect_stdout(stdout_capture):
        # Execute the user script
        {script}
        
        # Call main function and capture result
        result = main()
        
        # Validate that result is JSON serializable
        if result is not None:
            json.dumps(result)  # Test if it's JSON serializable
        
        # Return structured response
        response = {{
            "success": True,
            "result": result,
            "stdout": stdout_capture.getvalue()
        }}
        
except Exception as e:
    response = {{
        "success": False,
        "error": str(e),
        "traceback": traceback.format_exc(),
        "stdout": stdout_capture.getvalue()
    }}

print(json.dumps(response))
"""
    return safe_wrapper

def execute_with_nsjail(script: str) -> Dict[str, Any]:
    """
    Execute the script using nsjail for security.
    """
    # Create temporary file for the script
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        script_path = f.name
        f.write(script)
    
    try:
        # nsjail configuration for safe execution
        nsjail_cmd = [
            'nsjail',
            '--config', '/etc/nsjail.cfg',
            '--time_limit', '30',  # 30 second timeout
            '--rlimit_as', '512M',  # 512MB memory limit
            '--rlimit_cpu', '10',   # 10 seconds CPU time
            '--rlimit_fsize', '10M', # 10MB file size limit
            '--rlimit_nofile', '64', # 64 file descriptors
            '--cwd', '/tmp',
            '--bindmount', '/tmp:/tmp',
            '--bindmount', '/usr/lib/python3:/usr/lib/python3:ro',
            '--bindmount', '/usr/local/lib/python3:/usr/local/lib/python3:ro',
            '--bindmount', '/usr/bin/python3:/usr/bin/python3:ro',
            '--bindmount', '/usr/lib/x86_64-linux-gnu:/usr/lib/x86_64-linux-gnu:ro',
            '--', 'python3', script_path
        ]
        
        # Execute with nsjail
        result = subprocess.run(
            nsjail_cmd,
            capture_output=True,
            text=True,
            timeout=35  # Slightly longer than nsjail timeout
        )
        
        # Parse the JSON response from the script
        try:
            response_data = json.loads(result.stdout.strip())
            return response_data
        except json.JSONDecodeError:
            return {
                "success": False,
                "error": "Failed to parse script output as JSON",
                "stdout": result.stdout,
                "stderr": result.stderr
            }
            
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Script execution timed out",
            "stdout": "",
            "stderr": ""
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Execution error: {str(e)}",
            "stdout": "",
            "stderr": ""
        }
    finally:
        # Clean up temporary file
        try:
            os.unlink(script_path)
        except:
            pass

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "python-executor"})

@app.route('/execute', methods=['POST'])
def execute_script():
    """
    Execute a Python script and return the result of main() function.
    
    Expected JSON payload:
    {
        "script": "def main(): return {'hello': 'world'}"
    }
    
    Returns:
    {
        "result": ..., # return of the main() function
        "stdout": ... # the stdout of the script execution
    }
    """
    try:
        # Validate request
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400
        
        data = request.get_json()
        if not data or 'script' not in data:
            return jsonify({"error": "Request body must contain 'script' field"}), 400
        
        script = data['script']
        if not isinstance(script, str) or not script.strip():
            return jsonify({"error": "Script must be a non-empty string"}), 400
        
        # Validate script content
        is_valid, validation_message = validate_script(script)
        if not is_valid:
            return jsonify({"error": validation_message}), 400
        
        # Create safe execution wrapper
        safe_script = create_safe_script(script)
        
        # Execute with nsjail
        execution_result = execute_with_nsjail(safe_script)
        
        if not execution_result.get("success", False):
            return jsonify({
                "error": execution_result.get("error", "Unknown execution error"),
                "stdout": execution_result.get("stdout", ""),
                "stderr": execution_result.get("stderr", "")
            }), 400
        
        # Return successful result
        return jsonify({
            "result": execution_result.get("result"),
            "stdout": execution_result.get("stdout", "")
        })
        
    except Exception as e:
        app.logger.error(f"Unexpected error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False) 