import os
import json
import glob

brain_dir = r"C:\Users\Ephem\.gemini\antigravity\brain"
log_files = glob.glob(os.path.join(brain_dir, "*", ".system_generated", "logs", "overview.txt"))

# We want to parse the JSON logs line by line
ui_code = None
main_code = None

# Sort by modification time to process older logs first, so newer ones overwrite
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
                            content = args.get('CodeContent', '')
                            if 'ui.py' in target:
                                ui_code = content
                            elif 'main.py' in target:
                                main_code = content
            except Exception:
                pass

if ui_code:
    with open('ui_recovered.py', 'w', encoding='utf-8') as f:
        f.write(ui_code)
    print("Recovered ui_recovered.py")

if main_code:
    with open('main_recovered.py', 'w', encoding='utf-8') as f:
        f.write(main_code)
    print("Recovered main_recovered.py")
