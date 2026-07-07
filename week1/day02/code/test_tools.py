import pytest
import os
from pathlib import Path
from week1.day02.code.tools import read_file, write_file, run_python, search_web, resolve_path, SANDBOX_DIR

def test_write_and_read_file():
    # Test writing a file
    test_path = "test_dir/hello.txt"
    content = "Hello, Agent World!"
    
    write_res = write_file(test_path, content)
    assert "Success" in write_res
    assert test_path in write_res
    
    # Verify file exists on disk
    full_path = SANDBOX_DIR / test_path
    assert full_path.exists()
    assert full_path.is_file()
    
    # Test reading the file back
    read_res = read_file(test_path)
    assert read_res == content
    
    # Test reading non-existent file
    assert "Error" in read_file("does_not_exist.txt")
    
    # Clean up
    if full_path.exists():
        full_path.unlink()
    if full_path.parent.exists():
        full_path.parent.rmdir()

def test_sandbox_traversal_safety():
    # Test path escaping
    bad_path = "../../forbidden.txt"
    
    # Resolve path should raise PermissionError
    with pytest.raises(PermissionError):
        resolve_path(bad_path)
        
    # Tools should return security error messages rather than crashing
    read_res = read_file(bad_path)
    assert "Security Error" in read_res
    
    write_res = write_file(bad_path, "hack")
    assert "Security Error" in write_res

def test_run_python():
    # Execute a simple calculation
    code = "x = 40 + 2\nprint(f'Answer is {x}')"
    res = run_python(code)
    assert "Answer is 42" in res
    
    # Check syntax error handling
    bad_code = "print(invalid_var"
    res = run_python(bad_code)
    assert "SyntaxError" in res or "Standard Error" in res

def test_search_web():
    # Execute a search
    res = search_web("Python programming")
    assert "Search Results for:" in res
    assert "https://" in res or "http://" in res
