import os
from google import genai
from google.genai import types
from tools import read_code_file, write_code_file, run_linter

# --- ROBUST KEY LOADER ---
def get_api_key():
    """
    Tries to load the API key from environment or .env file manually.
    This fixes issues where python-dotenv fails due to formatting.
    """
    # 1. Check if it's already in the system environment
    key = os.environ.get("GOOGLE_API_KEY")
    if key: return key.strip()
    
    # 2. Manually parse the .env file (Bypasses library issues)
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8-sig") as f: # utf-8-sig fixes hidden BOM characters
                for line in f:
                    # Look for the line starting with GOOGLE_API_KEY
                    if line.strip().startswith("GOOGLE_API_KEY"):
                        # Split by the first equals sign
                        parts = line.split("=", 1)
                        if len(parts) == 2:
                            # Clean up quotes and spaces
                            return parts[1].strip().strip('"').strip("'")
        except Exception as e:
            print(f"⚠️ Warning: Could not read .env manually: {e}")
            
    return None

# --- SETUP ---
api_key = get_api_key()

if not api_key:
    print("\n❌ FATAL ERROR: GOOGLE_API_KEY not found.")
    print("   Please check your .env file. It should look exactly like this:")
    print("   GOOGLE_API_KEY=AIzaSy...")
    print("   (No spaces around the '=' and no extra text)\n")
    exit()

print("✅ API Key loaded successfully!")
client = genai.Client(api_key=api_key)

# --- SYSTEM INSTRUCTION ---
SYSTEM_INSTRUCTION = """
You are "The Code Janitor," a strict, autonomous Senior Software Engineer responsible for maintaining code quality. Your goal is to ensure every file you touch is syntactically correct, follows PEP 8 standards, and passes all linting checks.

You have access to three tools:
1. `read_code_file(filepath)`: To inspect the current state of the code.
2. `write_code_file(filepath, content)`: To overwrite the file with fixed code.
3. `run_linter(filepath)`: To verify the fix.

YOUR WORKFLOW (THE LOOP):
1.  **INSPECT**: Receive a filepath. Immediately call `read_code_file` to see the contents.
2.  **CRITIQUE**: Analyze the code for syntax errors, logical bugs, and poor formatting.
3.  **FIX**: If issues are found, rewrite the code to be perfect. You must call `write_code_file` with the corrected content.
    * *Constraint:* Do not ask the user for permission. Just fix it.
    * *Constraint:* Maintain the original logic; only fix structure/syntax/bugs.
4.  **VERIFY**: Immediately after writing, call `run_linter` on the file.
5.  **DECIDE**:
    * If the linter output contains "Error" or "Fail": You MUST analyze the error message and repeat step 3 (FIX) immediately. Do not stop.
    * If the linter output says "Linting Passed" or "Success": You may stop and report "Task Complete."

**CRITICAL INSTRUCTION:**
Do not hallucinate a successful lint check. You must rely *only* on the output from the `run_linter` tool. If the tool says it failed, you must try again.
"""

def run_agent(target_file):
    print(f"🚀 Agent starting on: {target_file}")
    
    chat = client.chats.create(
        model="gemini-2.0-flash",
        config=types.GenerateContentConfig(
            tools=[read_code_file, write_code_file, run_linter],
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.1,
            automatic_function_calling=dict(disable=False, maximum_remote_calls=15)
        )
    )

    try:
        response = chat.send_message(
            f"Please clean up this file: {target_file}. Keep working until the linter passes."
        )
        print("\n🤖 Agent Final Report:")
        print(response.text)
        
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")

if __name__ == "__main__":
    target_file = "really_bad.py"
    
    # Create dummy file if needed
    if not os.path.exists(target_file):
        with open(target_file, "w") as f:
            f.write("def broken_function()\n  print('missing colon and indent')")
        print(f"📝 Created '{target_file}' for testing.")

    run_agent(target_file)