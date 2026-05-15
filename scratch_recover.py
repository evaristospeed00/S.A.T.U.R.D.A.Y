import os
import json
import re

log_path = r"C:\Users\Ephem\.gemini\antigravity\brain\29cee669-ac01-401a-bd10-bd9964500ee7\.system_generated\logs\overview.txt"

with open(log_path, 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

out_lines = []

ui_matches = [m.start() for m in re.finditer(r'ui\.py', content)]
out_lines.append(f"ui.py mentioned {len(ui_matches)} times.")

if ui_matches:
    last_match = ui_matches[-1]
    start = max(0, last_match - 2000)
    end = min(len(content), last_match + 5000)
    out_lines.append("--- LAST UI MATCH CONTEXT ---")
    out_lines.append(content[start:end])

main_matches = [m.start() for m in re.finditer(r'main\.py', content)]
out_lines.append(f"main.py mentioned {len(main_matches)} times.")
if main_matches:
    last_match = main_matches[-1]
    start = max(0, last_match - 2000)
    end = min(len(content), last_match + 5000)
    out_lines.append("--- LAST MAIN MATCH CONTEXT ---")
    out_lines.append(content[start:end])

with open("recovered_snippets.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out_lines))

print("Saved to recovered_snippets.txt")
