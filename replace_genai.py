import os

def replace_in_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    new_content = content.replace(
        "from core.ollama_client import GenerativeModel as genai_GenerativeModel, configure as genai_configure",
        "from core.ollama_client import GenerativeModel as genai_GenerativeModel, configure as genai_configure"
    )
    new_content = new_content.replace(
        "genai_configure(api_key=_get_api_key())",
        "genai_configure(api_key=_get_api_key())"
    )
    new_content = new_content.replace(
        "genai_GenerativeModel(",
        "genai_GenerativeModel("
    )
    # Some places use model_name=... which my ollama_client ignores if it's there
    new_content = new_content.replace(
        "# from google import genai",
        "# # from google import genai"
    )
    new_content = new_content.replace(
        "# from google.genai import types",
        "# # from google.genai import types"
    )

    if content != new_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Updated {filepath}")

for root, _, files in os.walk(r"c:\Users\Ephem\Mark-XXX"):
    for file in files:
        if file.endswith('.py') and file != 'ollama_client.py':
            replace_in_file(os.path.join(root, file))

print("Done replacing.")
