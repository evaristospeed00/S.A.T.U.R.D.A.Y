import re
import os

filepath = r"c:\Users\Ephem\Mark-XXX\main.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. TOOL DECLARATIONS
tool_code = """
    {
        "name": "consult_brain",
        "description": (
            "CRITICAL: USE THIS TOOL FOR ANY COMPLEX QUESTION, LOGIC, OR TASK. "
            "You are ONLY the voice interface. You do not have knowledge. "
            "If the user asks you to explain something, solve a problem, write code, "
            "or do anything beyond simple small talk, you MUST call this tool. "
            "Pass the user's exact request as the query. Read the response to the user."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING", "description": "The user's request"}
            },
            "required": ["query"]
        }
    },"""

if "consult_brain" not in content:
    content = content.replace("TOOL_DECLARATIONS = [", "TOOL_DECLARATIONS = [" + tool_code)

# 2. EXECUTE TOOL
exec_code = """
            if name == "consult_brain":
                query = args.get("query", "")
                self.ui.write_log(f"Consultando a Ollama: {query}")
                print(f"[JARVIS] Consultando a Ollama: {query}")
                
                # Execute in background thread to not block audio loop
                def call_ollama():
                    import requests
                    try:
                        resp = requests.post("http://localhost:11434/api/chat", json={
                            "model": "minimax-m2.1:cloud",
                            "messages": [{"role": "user", "content": query}],
                            "stream": False
                        }, timeout=60)
                        resp.raise_for_status()
                        return resp.json()["message"]["content"]
                    except Exception as e:
                        return f"Error consultando el cerebro local: {e}"
                
                r = await loop.run_in_executor(None, call_ollama)
                result = r or "Sin respuesta."
"""

match = re.search(r"def _execute_tool.*?result\s*=\s*\"Done\.\"\s*try:\n", content, re.DOTALL)
if match:
    insert_pos = match.end()
    content = content[:insert_pos] + exec_code + content[insert_pos:]
else:
    print("Could not find _execute_tool try block")

# 3. SYSTEM PROMPT
prompt_code = """        sys_prompt = _load_system_prompt()
        sys_prompt += (
            "\\n\\nCRITICAL INSTRUCTION: You are ONLY the voice interface. "
            "For ANY complex query, deep reasoning, facts, or tasks, you MUST call the `consult_brain` tool. "
            "Do NOT try to answer complex questions yourself. Pass the user's prompt directly to `consult_brain` "
            "and then speak the result. Only answer directly for basic small talk like 'hello' or 'how are you'."
        )"""

content = content.replace("        sys_prompt = _load_system_prompt()", prompt_code)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Injected hybrid logic successfully.")
