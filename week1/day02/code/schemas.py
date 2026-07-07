from pydantic import BaseModel, Field
from typing import Dict, Any, Type

class ReadFileInput(BaseModel):
    """
    Read the contents of a file inside the sandboxed workspace.
    Use this tool when you need to inspect the contents of an existing report, script, log, or text file.
    """
    path: str = Field(
        ...,
        description="The relative path of the file to read (e.g., 'report.txt', 'scripts/calculate.py'). Traversal outside the sandbox is prevented."
    )

class WriteFileInput(BaseModel):
    """
    Write or overwrite text content to a file inside the sandboxed workspace.
    Use this tool when you need to save reports, generate python scripts, write logs, or persist data.
    Automatically creates parent folders if they don't exist.
    """
    path: str = Field(
        ...,
        description="The relative path where the file should be saved (e.g., 'output.txt', 'results/data.json')."
    )
    content: str = Field(
        ...,
        description="The exact text content to write to the file. Note: This completely replaces any existing content."
    )

class RunPythonInput(BaseModel):
    """
    Run a block of Python code in a sandboxed subprocess and get its printed output or errors.
    Use this tool when you need to execute math computations, process data, verify code correctness, 
    or run a script that was just written. It executes in the sandbox directory.
    """
    code: str = Field(
        ...,
        description="The complete, self-contained Python code block to execute. Print any outputs you want to see."
    )

class SearchWebInput(BaseModel):
    """
    Search the web for up-to-date information, news, API documentations, or search queries.
    Use this tool when the task requires external knowledge, current events, stock prices, weather, 
    or any factual information not available in your offline training.
    """
    query: str = Field(
        ...,
        description="The search query text (e.g. 'Apple stock price 2026', 'current weather in New York'). Keep it concise and specific."
    )

# Mapping of tool names to their respective Pydantic schemas
TOOL_SCHEMAS: Dict[str, Type[BaseModel]] = {
    "read_file": ReadFileInput,
    "write_file": WriteFileInput,
    "run_python": RunPythonInput,
    "search_web": SearchWebInput
}

def get_tool_metadata(tool_name: str) -> Dict[str, Any]:
    """
    Generate standard tool metadata (name, description, parameters schema) for LLM consumption.
    This structure is compatible with OpenAI and Gemini function calling specs.
    """
    if tool_name not in TOOL_SCHEMAS:
        raise ValueError(f"Unknown tool name: {tool_name}")
        
    schema_cls = TOOL_SCHEMAS[tool_name]
    
    # Extract description from class docstring
    description = schema_cls.__doc__.strip() if schema_cls.__doc__ else ""
    
    # Get JSON schema from Pydantic
    json_schema = schema_cls.model_json_schema()
    
    # Clean up standard Pydantic schema titles and definitions to make it easier for LLMs to read
    if "title" in json_schema:
        del json_schema["title"]
    for prop in json_schema.get("properties", {}).values():
        if "title" in prop:
            del prop["title"]
            
    return {
        "name": tool_name,
        "description": description,
        "parameters": json_schema
    }

def get_all_tools_metadata() -> list:
    """
    Get schemas for all registered tools.
    """
    return [get_tool_metadata(name) for name in TOOL_SCHEMAS.keys()]
