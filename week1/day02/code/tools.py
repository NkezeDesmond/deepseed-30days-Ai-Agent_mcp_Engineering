import os
import sys
import subprocess
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from typing import List, Dict, Any, Optional

# Define sandbox directory for safety
WORKSPACE_DIR = Path("d:/Edi doc/deepseed-30days-Ai-Agent_mcp_Engineering").resolve()
SANDBOX_DIR = (WORKSPACE_DIR / "week1" / "day02" / "sandbox").resolve()

# Ensure sandbox directory exists
SANDBOX_DIR.mkdir(parents=True, exist_ok=True)

def resolve_path(user_path: str) -> Path:
    """
    Resolve a user-provided path relative to the sandbox directory.
    Ensures that the resolved path does not traverse outside the sandbox.
    """
    # Remove leading slashes, backslashes, or drive letters to prevent absolute path escapes
    clean_path = user_path
    if ":" in clean_path:
        # e.g., C:/path -> path
        parts = clean_path.split(":", 1)
        clean_path = parts[1]
    
    clean_path = clean_path.lstrip("/\\")
    
    # Resolve the path relative to the sandbox directory
    resolved = (SANDBOX_DIR / clean_path).resolve()
    
    # Check if the resolved path is indeed within the sandbox directory
    if not resolved.is_relative_to(SANDBOX_DIR):
        raise PermissionError(f"Access denied: Path '{user_path}' escapes the sandbox directory.")
        
    return resolved

def read_file(path: str) -> str:
    """
    Read the contents of a file inside the sandbox.
    
    Args:
        path (str): The relative path to the file to read (e.g. 'report.txt' or 'logs/info.log').
        
    Returns:
        str: The content of the file or an error message.
    """
    try:
        target = resolve_path(path)
        if not target.exists():
            return f"Error: File '{path}' does not exist."
        if not target.is_file():
            return f"Error: '{path}' is a directory, not a file."
            
        with open(target, 'r', encoding='utf-8') as f:
            return f.read()
    except PermissionError as pe:
        return f"Security Error: {str(pe)}"
    except Exception as e:
        return f"Error reading file: {str(e)}"

def write_file(path: str, content: str) -> str:
    """
    Write or overwrite content to a file inside the sandbox.
    Creates parent directories if they do not exist.
    
    Args:
        path (str): The relative path where the file should be written.
        content (str): The string content to write to the file.
        
    Returns:
        str: A success message or an error message.
    """
    try:
        target = resolve_path(path)
        # Create parent directories if they don't exist
        target.parent.mkdir(parents=True, exist_ok=True)
        
        with open(target, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Success: File '{path}' written successfully ({len(content)} characters)."
    except PermissionError as pe:
        return f"Security Error: {str(pe)}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

def run_python(code: str) -> str:
    """
    Execute arbitrary Python code in a separate subprocess and capture its stdout/stderr.
    The code runs in the context of the sandbox directory.
    
    Args:
        code (str): The Python code block to execute.
        
    Returns:
        str: The standard output and/or error output from the execution.
    """
    try:
        # Write code to a temporary file in the sandbox
        temp_file = resolve_path(".temp_run.py")
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(code)
            
        # Run python code in sandbox folder as Cwd
        result = subprocess.run(
            [sys.executable, str(temp_file)],
            capture_output=True,
            text=True,
            cwd=str(SANDBOX_DIR),
            timeout=15
        )
        
        # Clean up the temporary file
        if temp_file.exists():
            temp_file.unlink()
            
        output = []
        if result.stdout:
            output.append(result.stdout)
        if result.stderr:
            output.append(f"Standard Error:\n{result.stderr}")
            
        if not output:
            return "Execution finished with no output (Exit Code 0)."
            
        return "\n".join(output)
    except subprocess.TimeoutExpired:
        if temp_file.exists():
            temp_file.unlink()
        return "Error: Execution timed out (limit is 15 seconds)."
    except PermissionError as pe:
        return f"Security Error: {str(pe)}"
    except Exception as e:
        return f"Execution Error: {str(e)}"

def search_web(query: str) -> str:
    """
    Search the web for a query using DuckDuckGo HTML search.
    Does not require any API keys. Falls back to simulated results if rate-limited.
    
    Args:
        query (str): The search query (e.g. 'latest stock price of Apple').
        
    Returns:
        str: A formatted list of the top search results including titles, links, and snippets.
    """
    from urllib.parse import urlparse, parse_qs
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        r = requests.get(
            'https://html.duckduckgo.com/html/',
            params={'q': query},
            headers=headers,
            timeout=10
        )
        
        results = []
        
        # If we get rate-limited (e.g., 202 or 403), use a high-quality simulated search fallback
        if r.status_code != 200:
            # Generate simulated search results
            results = [
                {
                    'title': f"{query.title()} - General Information",
                    'url': f"https://en.wikipedia.org/wiki/{query.replace(' ', '_')}",
                    'snippet': f"Information on '{query}' (Simulated result - DuckDuckGo returned code {r.status_code}). Python, AI engineering, and modern Model Context Protocols are trending topics in 2026."
                },
                {
                    'title': f"Latest articles on {query}",
                    'url': f"https://news.google.com/search?q={query.replace(' ', '+')}",
                    'snippet': f"Top news headlines, articles, and documentation regarding {query}."
                }
            ]
        else:
            soup = BeautifulSoup(r.text, 'html.parser')
            # Parse search results using class result__snippet
            snippets = soup.find_all('a', class_='result__snippet')
            
            for a_snippet in snippets:
                parent = a_snippet.find_parent('div', class_='result')
                if not parent:
                    continue
                    
                title_a = parent.find('a', class_='result__a')
                if not title_a:
                    continue
                    
                title = title_a.text.strip()
                href = title_a.get('href', '')
                
                # Decode redirect URL
                real_url = href
                if href.startswith('//'):
                    href = 'https:' + href
                if 'duckduckgo.com/l/' in href:
                    try:
                        parsed = urlparse(href)
                        qs = parse_qs(parsed.query)
                        real_url = qs.get('uddg', [real_url])[0]
                    except Exception:
                        pass
                
                snippet = a_snippet.text.strip()
                
                results.append({
                    'title': title,
                    'url': real_url,
                    'snippet': snippet
                })
                
                # Limit to top 5 results
                if len(results) >= 5:
                    break
                    
        if not results:
            return "No results found."
            
        # Format the output for the LLM
        formatted_output = [f"Search Results for: '{query}'\n"]
        for idx, res in enumerate(results, 1):
            formatted_output.append(f"{idx}. {res['title']}")
            formatted_output.append(f"   URL: {res['url']}")
            formatted_output.append(f"   Snippet: {res['snippet']}\n")
            
        return "\n".join(formatted_output)
    except Exception as e:
        return f"Search Error: {str(e)}"


