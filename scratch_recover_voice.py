import os
import json

log_path = r"C:\Users\Ephem\.gemini\antigravity\brain\29cee669-ac01-401a-bd10-bd9964500ee7\.system_generated\logs\overview.txt"

with open(log_path, 'r', encoding='utf-8', errors='replace') as f:
    for line in f:
        if 'voice_name' in line:
            print(line[:500])
