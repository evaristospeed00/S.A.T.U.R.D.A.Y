import os

filepath = r"c:\Users\Ephem\Mark-XXX\ui.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the API key check
old_check = """        self._api_key_ready = self._api_keys_exist()
        if not self._api_key_ready:
            self._show_setup_ui()"""
new_check = """        self._api_key_ready = True
        # Bypassed for Ollama
        # if not self._api_key_ready:
        #     self._show_setup_ui()"""
        
content = content.replace(old_check, new_check)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Patched ui.py to bypass API key.")
