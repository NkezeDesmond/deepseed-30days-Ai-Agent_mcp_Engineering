import os
import streamlit as st
from pathlib import Path
import json

# Import our custom modules
from week1.day02.code.tools import read_file, write_file, run_python, search_web, SANDBOX_DIR
from week1.day02.code.schemas import get_tool_metadata, TOOL_SCHEMAS
from week1.day02.code.agent import run_agent_simulation, run_gemini_agent, run_openai_agent, execute_tool

# Set page config
st.set_page_config(
    page_title="Day 2: Tool Design & Function Calling",
    page_icon="🛠️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (CSS)
st.markdown("""
<style>
    /* Main container styling */
    .stApp {
        background-color: #0b0f19;
        color: #e2e8f0;
        font-family: 'Inter', -apple-system, sans-serif;
    }
    
    /* Header and Title styling */
    h1, h2, h3 {
        color: #f1f5f9 !important;
        font-weight: 700;
        letter-spacing: -0.025em;
    }
    
    .main-title {
        background: linear-gradient(135deg, #818cf8 0%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        color: #94a3b8;
        font-size: 1.15rem;
        margin-bottom: 2rem;
    }
    
    /* Cards and Containers */
    .glass-card {
        background-color: rgba(30, 41, 59, 0.45);
        border: 1px solid rgba(148, 163, 184, 0.1);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    /* Sidebar styling */
    .css-1d391kg, [data-testid="stSidebar"] {
        background-color: #0f172a !important;
        border-right: 1px solid rgba(148, 163, 184, 0.1);
    }
    
    /* Custom buttons */
    .stButton>button {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: 600 !important;
        transition: all 0.2s ease-in-out !important;
        box-shadow: 0 4px 10px rgba(79, 70, 229, 0.3) !important;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 15px rgba(79, 70, 229, 0.4) !important;
    }
    
    /* Agent Reasoning Logs */
    .step-header {
        font-weight: 700;
        color: #818cf8;
        font-size: 0.95rem;
        margin-top: 1rem;
        margin-bottom: 0.25rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .thought-box {
        background-color: rgba(99, 102, 241, 0.08);
        border-left: 4px solid #6366f1;
        border-radius: 4px;
        padding: 1rem;
        margin-bottom: 1rem;
        font-family: inherit;
    }
    
    .tool-box {
        background-color: rgba(245, 158, 11, 0.08);
        border-left: 4px solid #f59e0b;
        border-radius: 4px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    
    .observation-box {
        background-color: rgba(15, 23, 42, 0.8);
        border-left: 4px solid #64748b;
        border-radius: 4px;
        padding: 1rem;
        margin-bottom: 1rem;
        font-family: 'Fira Code', 'Courier New', Courier, monospace;
        font-size: 0.9rem;
        white-space: pre-wrap;
    }
    
    .answer-box {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(5, 150, 105, 0.1) 100%);
        border: 1px solid #10b981;
        border-radius: 8px;
        padding: 1.5rem;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    
    .answer-title {
        color: #10b981;
        font-weight: 700;
        font-size: 1.1rem;
        margin-bottom: 0.5rem;
    }
    
    /* Tab active indicator styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent !important;
        border-radius: 4px 4px 0px 0px;
        color: #94a3b8;
        font-weight: 600;
        font-size: 1rem;
    }
    
    .stTabs [aria-selected="true"] {
        color: #818cf8 !important;
        border-bottom-color: #818cf8 !important;
    }
</style>
""", unsafe_allow_html=True)

# Application Header
st.markdown("<div class='main-title'>🛠️ Agent Tool Sandbox</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Day 2 — Deepening Tool Design & Function Calling in AI Agent Engineering</div>", unsafe_allow_html=True)

# Initialize Session State
if "api_provider" not in st.session_state:
    st.session_state.api_provider = "Simulator"
if "gemini_key" not in st.session_state:
    st.session_state.gemini_key = ""
if "openai_key" not in st.session_state:
    st.session_state.openai_key = ""

# Sidebar Configuration
with st.sidebar:
    st.markdown("### ⚙️ Engine Settings")
    st.session_state.api_provider = st.selectbox(
        "Select LLM Engine",
        ["Simulator", "Gemini (API)", "OpenAI (API)"],
        index=["Simulator", "Gemini (API)", "OpenAI (API)"].index(st.session_state.api_provider)
    )
    
    if st.session_state.api_provider == "Gemini (API)":
        st.session_state.gemini_key = st.text_input(
            "Gemini API Key",
            value=st.session_state.gemini_key,
            type="password",
            placeholder="AIzaSy..."
        )
        st.caption("Using model: `gemini-1.5-flash`")
    elif st.session_state.api_provider == "OpenAI (API)":
        st.session_state.openai_key = st.text_input(
            "OpenAI API Key",
            value=st.session_state.openai_key,
            type="password",
            placeholder="sk-proj-..."
        )
        st.caption("Using model: `gpt-4o-mini`")
        
    st.markdown("---")
    st.markdown("### 📁 Workspace Info")
    st.code(f"Sandbox Directory:\n{SANDBOX_DIR}")
    
    st.markdown("---")
    st.markdown("### 📘 Learning Goals")
    st.markdown("""
    - **Clear Descriptions**: Docstrings inform the LLM when to use which tool.
    - **Strict Input Schemas**: JSON schema validation prevents formatting errors.
    - **Sandboxed Actions**: File operations and code execution are isolated.
    """)

# Create Tabs
tab_sandbox, tab_lab, tab_schema, tab_files = st.tabs([
    "🚀 Agent Sandbox", 
    "🧪 Tool Lab", 
    "🔍 Schema Explorer", 
    "📂 Sandbox Files"
])

# ==========================================
# TAB 1: AGENT SANDBOX
# ==========================================
with tab_sandbox:
    st.subheader("Run an Agent Task")
    st.write(
        "Submit a natural language instruction to the agent. The agent will autonomously decide "
        "which tools to execute, in what order, using the ReAct (Reasoning + Action) loop."
    )
    
    # Suggested Prompts
    st.markdown("**Example Tasks:**")
    example_prompts = [
        "Calculate the 10th Fibonacci number and write it to fibonacci.txt.",
        "Search the web for Apple's current stock price, project its growth over 5 years at 8% CAGR, and write the report to stock_report.txt.",
        "Search for the latest news in artificial intelligence and compile it into a newsletter.txt."
    ]
    
    col_ex1, col_ex2, col_ex3 = st.columns(3)
    with col_ex1:
        if st.button("Project Apple Stock", key="ex1"):
            st.session_state.task_input = example_prompts[1]
    with col_ex2:
        if st.button("Calc Fibonacci 10", key="ex2"):
            st.session_state.task_input = example_prompts[0]
    with col_ex3:
        if st.button("Get AI News Letter", key="ex3"):
            st.session_state.task_input = example_prompts[2]

    # Task input field
    task = st.text_area(
        "What task should the agent perform?",
        value=st.session_state.get("task_input", ""),
        height=100,
        placeholder="Enter your instructions here..."
    )
    
    # Run Agent Button
    if st.button("Launch Agent Run 🚀"):
        if not task.strip():
            st.warning("Please enter a valid task description.")
        else:
            st.markdown("### 📊 Live Agent Execution Log")
            
            # Setup the generator based on selected provider
            if st.session_state.api_provider == "Simulator":
                agent_runner = run_agent_simulation(task)
            elif st.session_state.api_provider == "Gemini (API)":
                if not st.session_state.gemini_key:
                    st.error("Please enter a Gemini API Key in the sidebar.")
                    agent_runner = None
                else:
                    agent_runner = run_gemini_agent(task, st.session_state.gemini_key)
            elif st.session_state.api_provider == "OpenAI (API)":
                if not st.session_state.openai_key:
                    st.error("Please enter an OpenAI API Key in the sidebar.")
                    agent_runner = None
                else:
                    agent_runner = run_openai_agent(task, st.session_state.openai_key)
            
            # Run the loop and update the screen
            if agent_runner:
                for step in agent_runner:
                    # Depending on step type, display differently
                    step_num = step["step"]
                    st.markdown(f"<div class='step-header'>Step {step_num}</div>", unsafe_allow_html=True)
                    
                    if step["type"] == "thought":
                        st.markdown(f"<div class='thought-box'><b>Thought:</b><br>{step['content']}</div>", unsafe_allow_html=True)
                        
                    elif step["type"] == "tool_call":
                        args_str = json.dumps(step["arguments"], indent=2)
                        st.markdown(f"""
                        <div class='tool-box'>
                            <b>Tool Call:</b> <code>{step['tool_name']}</code>
                            <pre style='background: #111; color: #f59e0b; padding: 10px; border-radius: 4px; margin-top: 5px;'>{args_str}</pre>
                        </div>
                        """, unsafe_allow_html=True)
                        
                    elif step["type"] == "observation":
                        st.markdown("<b>Observation / Result:</b>", unsafe_allow_html=True)
                        st.markdown(f"<div class='observation-box'>{step['content']}</div>", unsafe_allow_html=True)
                        
                    elif step["type"] == "error":
                        st.error(step["content"])
                        
                    elif step["type"] == "final_answer":
                        st.markdown(f"""
                        <div class='answer-box'>
                            <div class='answer-title'>🏁 Final Answer / Completion</div>
                            <div>{step['content']}</div>
                        </div>
                        """, unsafe_allow_html=True)

# ==========================================
# TAB 2: TOOL LAB
# ==========================================
with tab_lab:
    st.subheader("Manual Tool Testing Lab")
    st.write(
        "Test each tool manually. Input parameters directly, see the JSON schema that would be sent to "
        "the LLM, and execute the tool to view the output immediately."
    )
    
    # Tool Selection
    selected_tool = st.selectbox(
        "Select Tool to Test",
        ["read_file", "write_file", "run_python", "search_web"]
    )
    
    col_fields, col_schema = st.columns([2, 1])
    
    with col_schema:
        st.markdown("### 📋 LLM Schema View")
        metadata = get_tool_metadata(selected_tool)
        st.markdown(f"**Tool Name:** `{metadata['name']}`")
        st.markdown(f"**Description:** *{metadata['description']}*")
        st.markdown("**Parameters (JSON Schema):**")
        st.json(metadata['parameters'])
        
    with col_fields:
        st.markdown("### 🧪 Form Parameters")
        
        if selected_tool == "read_file":
            path_val = st.text_input("Relative File Path", "report.txt")
            if st.button("Execute read_file"):
                with st.spinner("Executing..."):
                    res = read_file(path_val)
                st.markdown("**Output:**")
                st.code(res)
                
        elif selected_tool == "write_file":
            path_val = st.text_input("Relative File Path", "notes/note1.txt")
            content_val = st.text_area("File Content", "Enter document text here...")
            if st.button("Execute write_file"):
                with st.spinner("Executing..."):
                    res = write_file(path_val, content_val)
                st.markdown("**Output:**")
                st.code(res)
                
        elif selected_tool == "run_python":
            code_val = st.text_area(
                "Python Code to Execute",
                value="import math\nfor i in range(1, 6):\n    print(f'Line {i}: factorial = {math.factorial(i)}')",
                height=150
            )
            if st.button("Execute run_python"):
                with st.spinner("Executing..."):
                    res = run_python(code_val)
                st.markdown("**Output:**")
                st.code(res)
                
        elif selected_tool == "search_web":
            query_val = st.text_input("Search Query", "weather in London tomorrow")
            if st.button("Execute search_web"):
                with st.spinner("Searching..."):
                    res = search_web(query_val)
                st.markdown("**Output:**")
                st.markdown(f"<div class='observation-box'>{res}</div>", unsafe_allow_html=True)

# ==========================================
# TAB 3: SCHEMA EXPLORER
# ==========================================
with tab_schema:
    st.subheader("Schema Design & LLM Tool Selection")
    
    st.markdown("""
    When an LLM utilizes tools, it receives a text description of the tool name, what the tool does, and a schema for its parameters.
    Based **solely** on these descriptions, the LLM decides which tool to call.
    
    ### 🔑 Core Principles of Tool Design:
    1. **Clear, Intent-Driven Names**: Choose unambiguous names (e.g. `search_web` instead of `utils_search`).
    2. **High-Quality Descriptions**: Explain *what* the tool does, *when* the LLM should choose it, and *what* it returns.
    3. **Strict Parameter Constraints**: Define variables, types, and constraints precisely to prevent the LLM from outputting garbage.
    """)
    
    # Grid of schemas
    for name in TOOL_SCHEMAS.keys():
        meta = get_tool_metadata(name)
        with st.expander(f"🔍 Schema for `{name}`"):
            st.markdown(f"**LLM Description:** {meta['description']}")
            st.markdown("**JSON Schema:**")
            st.json(meta['parameters'])

# ==========================================
# TAB 4: SANDBOX FILES
# ==========================================
with tab_files:
    st.subheader("Sandbox Workspace File Manager")
    st.write("Browse and read the files currently located inside the agent sandbox directory.")
    
    # Helper to scan sandbox directory recursively
    def get_sandbox_files():
        file_list = []
        for path in SANDBOX_DIR.rglob('*'):
            if path.name == ".temp_run.py":
                continue # ignore temporary python files
            if path.is_file():
                rel_path = path.relative_to(SANDBOX_DIR)
                file_list.append(rel_path.as_posix())
        return file_list

    files = get_sandbox_files()
    
    if not files:
        st.info("The sandbox workspace is currently empty. Run the agent or write files in the lab to populate it.")
    else:
        st.markdown(f"**Found {len(files)} files in the sandbox workspace:**")
        
        selected_file = st.selectbox("Select File to View", files)
        
        col1, col2 = st.columns([4, 1])
        
        with col1:
            try:
                full_path = SANDBOX_DIR / selected_file
                size = full_path.stat().st_size
                content = full_path.read_text(encoding='utf-8', errors='replace')
                st.caption(f"Path: `sandbox/{selected_file}` | Size: {size} bytes")
                
                # Determine language for formatting
                ext = Path(selected_file).suffix.lower()
                lang = "python" if ext == ".py" else ("json" if ext == ".json" else "text")
                
                st.code(content, language=lang)
            except Exception as e:
                st.error(f"Error reading file: {str(e)}")
                
        with col2:
            st.markdown("### Actions")
            if st.button("Delete File 🗑️"):
                try:
                    (SANDBOX_DIR / selected_file).unlink()
                    st.success("File deleted successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error deleting file: {str(e)}")
                    
            if st.button("Clean Sandbox 🧼"):
                try:
                    for f in SANDBOX_DIR.rglob('*'):
                        if f.is_file():
                            f.unlink()
                    st.success("Sandbox cleaned!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error cleaning sandbox: {str(e)}")
