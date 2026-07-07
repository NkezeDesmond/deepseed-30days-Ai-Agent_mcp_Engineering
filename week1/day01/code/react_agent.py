import os
import re
import sys
import math
import time
from dotenv import load_dotenv
import google.generativeai as genai

# Reconfigure stdout/stderr encoding to utf-8 to safely handle any LLM output in Windows consoles
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# Load environment variables (such as GEMINI_API_KEY from .env)
load_dotenv()

# Configure the Gemini API client
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("Error: GEMINI_API_KEY not found in environment or .env file.")
    sys.exit(1)

genai.configure(api_key=api_key)

# ==========================================
# 1. Tool Definitions
# ==========================================
def calculate(expression: str) -> str:
    """
    Safely evaluate basic arithmetic expressions.
    Supports operations: +, -, *, /, **, (, ) and numbers.
    """
    # Clean expression: remove any characters that aren't math symbols or numbers
    clean_expr = re.sub(r"[^0-9\+\-\*\/\(\)\.\s\*]", "", expression)
    try:
        # Use a safe dict for evaluation
        allowed_names = {"math": math, "abs": abs, "round": round}
        # Evaluate clean expression
        res = eval(clean_expr, {"__builtins__": None}, allowed_names)
        return str(res)
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"

def get_word_count(text: str) -> str:
    """
    Count the number of words in a given text string.
    """
    words = text.strip().split()
    return str(len(words))

# Tool Registry map
TOOLS = {
    "calculate": calculate,
    "get_word_count": get_word_count
}

# ==========================================
# 2. ReAct System Prompt & Formatting
# ==========================================
SYSTEM_PROMPT = """
You are a helpful assistant that reasons and acts to solve a query.
You run in a loop of Thought, Action, Observation, Thought, Action, Observation, etc.
You have access to the following tools:

- calculate: Run basic arithmetic operations (e.g. 2 + 2, 5 * 10 / 2).
  Usage: calculate: <math_expression>
  Example: calculate: (3.14 * 2) + 5
  
- get_word_count: Count the number of words in a given text block.
  Usage: get_word_count: <text_string>
  Example: get_word_count: hello world this is a test

Format rules:
You must respond in exactly this format. Do not skip any prefixes:

Thought: Reason about what to do next.
Action: <tool_name>: <argument>

After the Action, the user will execute the tool and provide you with an Observation.
You will then reason again and choose another action, or give your final answer.

When you have found the answer, output in this format:
Final Answer: <the final output to the user>

Let's begin!
"""

# ==========================================
# 3. Core ReAct Loop
# ==========================================
def run_react_agent(query: str, max_turns: int = 6):
    """
    Runs the ReAct loop:
    1. Formulates the history.
    2. Feeds it to the LLM.
    3. Parses output for Thought, Action, or Final Answer.
    4. Executes tools and loops until Final Answer or max_turns is reached.
    """
    print(f"\n[ReAct Agent] Running for Query: '{query}'")
    print("=" * 60)
    
    # Initialize the conversation log with our system prompt and user query
    history = SYSTEM_PROMPT + f"\nUser Query: {query}\n"
    
    # Initialize the model (using Gemini 1.5 Flash for fast reasoning)
    model = genai.GenerativeModel("gemini-1.5-flash")
    
    turn = 1
    while turn <= max_turns:
        print(f"\n--- Turn {turn} / {max_turns} ---")
        
        # Call the LLM to get the next reasoning step
        try:
            # We pass the full history string to maintain the pure text-based context loop
            response = model.generate_content(history)
            response_text = response.text.strip()
        except Exception as e:
            print(f"API Error: {str(e)}")
            break
            
        print(response_text)
        
        # Add the LLM's response to the running history log
        history += "\n" + response_text + "\n"
        
        # 1. Check if the agent outputted the Final Answer
        if "Final Answer:" in response_text:
            final_match = re.search(r"Final Answer:\s*(.*)", response_text, re.DOTALL)
            final_answer = final_match.group(1).strip() if final_match else "Completed."
            print("\n" + "=" * 60)
            print(f"[SUCCESS] {final_answer}")
            print("=" * 60)
            break
            
        # 2. Parse the Action to execute
        action_match = re.search(r"Action:\s*(\w+)\s*:\s*(.*)", response_text)
        
        if action_match:
            tool_name = action_match.group(1).strip()
            tool_arg = action_match.group(2).strip()
            
            # Look up and run the tool
            if tool_name in TOOLS:
                print(f"[TOOL] Running tool '{tool_name}' with argument: '{tool_arg}'")
                tool_output = TOOLS[tool_name](tool_arg)
                print(f"[OBSERVATION] {tool_output}")
                
                # Append the observation back to the history so the agent can reason about it next turn
                history += f"Observation: {tool_output}\n"
            else:
                error_msg = f"Error: Tool '{tool_name}' is not registered."
                print(f"[ERROR] {error_msg}")
                history += f"Observation: {error_msg}\n"
        else:
            # The agent did not output a recognizable Action or Final Answer
            error_msg = "Error: Format incorrect. Please output 'Action: <tool_name>: <argument>' or 'Final Answer: <answer>'."
            print("[WARNING] Format warning: Agent did not provide Action or Final Answer.")
            history += f"\nObservation: {error_msg}\n"
            
        turn += 1
        time.sleep(1) # Small delay to avoid API rate limits
        
    if turn > max_turns:
        print(f"\n[WARNING] Reached maximum limit of {max_turns} turns without a Final Answer.")

# ==========================================
# 4. Entrypoint
# ==========================================
if __name__ == "__main__":
    # Standard testing prompt
    default_prompt = "Calculate the square root of 144, multiply it by 3, and count the words in the phrase 'antigravity is awesome'"
    
    # Allow passing custom prompt from command line args
    user_prompt = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else default_prompt
    
    run_react_agent(user_prompt)

