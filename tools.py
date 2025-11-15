import os
import subprocess
import logging

# --- OBSERVABILITY SETUP ---
# This creates a file named 'agent_trace.log' that records every move
logging.basicConfig(
    filename='agent_trace.log', 
    level=logging.INFO, 
    format='%(asctime)s - %(message)s',
    filemode='w' # Overwrite log each time
)

def read_code_file(filepath: str):
    """Reads the content of a file from the local system."""
    logging.info(f"👀 TOOL ACTION: Reading file '{filepath}'")  # <--- THE TRACE
    try:
        if not os.path.exists(filepath):
            return f"Error: The file '{filepath}' does not exist."
        
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        return content
    except Exception as e:
        logging.error(f"❌ READ ERROR: {str(e)}")
        return f"Error reading file: {str(e)}"

def write_code_file(filepath: str, content: str):
    """Overwrites a file with new code content."""
    logging.info(f"✏️ TOOL ACTION: Writing to '{filepath}'") # <--- THE TRACE
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Success: File '{filepath}' has been updated."
    except Exception as e:
        logging.error(f"❌ WRITE ERROR: {str(e)}")
        return f"Error writing file: {str(e)}"

def run_linter(filepath: str):
    """Runs 'pylint' on a file to check for syntax errors."""
    logging.info(f"⚖️ TOOL ACTION: Running Linter on '{filepath}'") # <--- THE TRACE
    
    if not os.path.exists(filepath):
        return "Error: File not found, cannot lint."

    try:
        result = subprocess.run(
            ["pylint", filepath, "--disable=C0111", "--score=n"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            logging.info("✅ LINTER RESULT: Passed")
            return "Linting Passed: No errors found."
        else:
            logging.warning(f"⚠️ LINTER RESULT: Failed (Errors found)")
            return f"Linting Failed. Errors found:\n{result.stdout}"
            
    except FileNotFoundError:
        return "Error: Pylint is not installed."