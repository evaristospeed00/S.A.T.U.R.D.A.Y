import json
import os

with open("ui_edits.json", "r", encoding="utf-8") as f:
    edits = json.load(f)

with open(r"c:\Users\Ephem\Mark-XXX\ui.py", "r", encoding="utf-8") as f:
    content = f.read()

applied_count = 0
for edit_batch in edits:
    # Some edits are strings containing JSON arrays
    if isinstance(edit_batch, str):
        try:
            edit_batch = json.loads(edit_batch)
        except Exception:
            continue
            
    for edit in edit_batch:
        if isinstance(edit, dict):
            target = edit.get("TargetContent", "")
            replacement = edit.get("ReplacementContent", "")
            
            if target and replacement:
                if target in content:
                    content = content.replace(target, replacement)
                    applied_count += 1
                else:
                    print(f"Failed to find target starting with: {target[:50]}")

with open(r"c:\Users\Ephem\Mark-XXX\ui.py", "w", encoding="utf-8") as f:
    f.write(content)

print(f"Applied {applied_count} edits to ui.py")
