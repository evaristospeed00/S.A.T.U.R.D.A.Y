import os
import json
import glob

brain_dir = r"C:\Users\Ephem\.gemini\antigravity\brain"
log_files = glob.glob(os.path.join(brain_dir, "*", ".system_generated", "logs", "overview.txt"))

ui_code = None
log_files.sort(key=os.path.getmtime)

for log_path in log_files:
    with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            try:
                data = json.loads(line)
                if 'tool_calls' in data:
                    for call in data['tool_calls']:
                        if call.get('name') == 'write_to_file':
                            args = call.get('args', {})
                            target = args.get('TargetFile', '')
                            # Exact match or endswith to avoid matching patch_ui.py
                            if target.endswith(r'\ui.py') or target.endswith('/ui.py'):
                                ui_code = args.get('CodeContent', '')
            except Exception:
                pass

if ui_code:
    with open('ui_recovered.py', 'w', encoding='utf-8') as f:
        f.write(ui_code)
    print("Recovered ui_recovered.py")
else:
    print("No write_to_file found for ui.py")
