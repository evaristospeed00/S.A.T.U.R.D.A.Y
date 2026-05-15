import os
import json

log_path = r"C:\Users\Ephem\.gemini\antigravity\brain\29cee669-ac01-401a-bd10-bd9964500ee7\.system_generated\logs\overview.txt"

with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

edits_ui = []
edits_main = []

for line in content.splitlines():
    try:
        data = json.loads(line)
        if 'tool_calls' in data:
            for call in data['tool_calls']:
                name = call.get('name')
                if name in ('replace_file_content', 'multi_replace_file_content'):
                    args = call.get('args', {})
                    target = args.get('TargetFile', '')
                    chunks = args.get('ReplacementChunks', [])
                    
                    # Some tool calls use 'replace_file_content' which has StartLine/EndLine instead of chunks
                    if name == 'replace_file_content' and 'StartLine' in args:
                        chunks = [{
                            'StartLine': args.get('StartLine'),
                            'EndLine': args.get('EndLine'),
                            'TargetContent': args.get('TargetContent'),
                            'ReplacementContent': args.get('ReplacementContent')
                        }]
                    
                    if 'ui.py' in target:
                        edits_ui.append(chunks)
                    elif 'main.py' in target:
                        edits_main.append(chunks)
    except Exception:
        pass

with open('ui_edits.json', 'w', encoding='utf-8') as f:
    json.dump(edits_ui, f, indent=2)

with open('main_edits.json', 'w', encoding='utf-8') as f:
    json.dump(edits_main, f, indent=2)

print(f"Extracted {len(edits_ui)} edits for ui.py and {len(edits_main)} edits for main.py")
