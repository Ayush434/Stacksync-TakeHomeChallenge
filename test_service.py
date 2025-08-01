#!/usr/bin/env python3
"""
Test script for the Python Code Execution Service
"""

import requests
import json
import time

BASE_URL = "http://localhost:8080"

def test_health():
    """Test the health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health check status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_basic_execution():
    """Test basic script execution"""
    print("\nTesting basic script execution...")
    script = """
def main():
    return {"message": "Hello, World!", "status": "success"}
"""
    
    try:
        response = requests.post(
            f"{BASE_URL}/execute",
            json={"script": script},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Basic execution failed: {e}")
        return False

def test_pandas_numpy():
    """Test pandas and numpy functionality"""
    print("\nTesting pandas and numpy...")
    script = """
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
"""
    
    try:
        response = requests.post(
            f"{BASE_URL}/execute",
            json={"script": script},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Pandas/numpy test failed: {e}")
        return False

def test_os_operations():
    """Test safe OS operations"""
    print("\nTesting OS operations...")
    script = """
import os

def main():
    # Get current working directory
    cwd = os.getcwd()
    
    # List files in current directory
    files = os.listdir('.')
    
    return {
        "current_directory": cwd,
        "files": files[:5]  # Limit to first 5 files
    }
"""
    
    try:
        response = requests.post(
            f"{BASE_URL}/execute",
            json={"script": script},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"OS operations test failed: {e}")
        return False

def test_error_handling():
    """Test error handling"""
    print("\nTesting error handling...")
    
    # Test missing main function
    print("Testing missing main function...")
    script_without_main = """
def other_function():
    return "test"
"""
    
    try:
        response = requests.post(
            f"{BASE_URL}/execute",
            json={"script": script_without_main},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error handling test failed: {e}")
    
    # Test syntax error
    print("\nTesting syntax error...")
    script_with_syntax_error = """
def main():
    return {"test": "value"
"""
    
    try:
        response = requests.post(
            f"{BASE_URL}/execute",
            json={"script": script_with_syntax_error},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Syntax error test failed: {e}")
    
    # Test dangerous operation
    print("\nTesting dangerous operation...")
    script_with_dangerous_op = """
import subprocess

def main():
    return {"test": "dangerous"}
"""
    
    try:
        response = requests.post(
            f"{BASE_URL}/execute",
            json={"script": script_with_dangerous_op},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Dangerous operation test failed: {e}")

def test_stdout_capture():
    """Test stdout capture"""
    print("\nTesting stdout capture...")
    script = """
def main():
    print("This should be captured in stdout")
    print("Multiple lines of output")
    return {"message": "Check stdout field"}
"""
    
    try:
        response = requests.post(
            f"{BASE_URL}/execute",
            json={"script": script},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Stdout capture test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Starting Python Code Execution Service tests...")
    print("=" * 50)
    
    tests = [
        test_health,
        test_basic_execution,
        test_pandas_numpy,
        test_os_operations,
        test_stdout_capture,
        test_error_handling
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"Test {test.__name__} failed with exception: {e}")
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
    else:
        print("❌ Some tests failed. Check the output above.")

if __name__ == "__main__":
    main() 