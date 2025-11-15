# The Code Janitor: Autonomous Refactoring Agent

**Capstone Submission for Agents Intensive**

## Project Overview
The Code Janitor is an autonomous agent designed to maintain code quality in a CI/CD pipeline. Unlike standard linters that just *report* errors, Code Janitor **fixes** them. It enters a self-correcting loop until the code passes strict verification.

## Key Features Implemented
I selected the following features for this capstone:

### 1. Loop Agent (Architecture)
The agent uses a `while` loop logic (Feedback Loop). It does not stop at the first fix. It verifies its own work using a linter, and if the verification fails, it feeds the error message back into the context to attempt a new fix.
- **Evidence:** See `main.py` (lines 30-45) and the trace logs showing multiple attempts.

### 2. Tools & MCP (Function Calling)
I implemented a custom toolset (`tools.py`) mimicking the Model Context Protocol:
- `read_code_file`: File system access.
- `write_code_file`: Safe overwriting capability.
- `run_linter`: Execution of system-level commands (`pylint`) to provide ground-truth feedback.

### 3. Observability (Tracing)
The system includes a dedicated logging layer. Every tool execution, file access, and linter result is timestamped and recorded in `agent_trace.log`.
- **Evidence:** See `agent_trace.log` for a detailed execution history.

## How to Run
1. Install dependencies: `pip install -r requirements.txt`
2. Add API Key to `.env`.
3. Run: `python main.py`

## Tech Stack
- Python 3.10+
- Google Gemini 2.0 Flash
- Google GenAI SDK
- Pylint