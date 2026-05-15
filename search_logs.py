import os
import json
import glob

brain_dir = r"C:\Users\Ephem\.gemini\antigravity\brain"
log_files = glob.glob(os.path.join(brain_dir, "*", ".system_generated", "logs", "overview.txt"))

with open('search_results.txt', 'w', encoding='utf-8') as out:
    for log_path in log_files:
        with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if 'voice_name' in line or 'S.A.T.U.R.D.A.Y' in line or 'Aoede' in line or 'Puck' in line or 'Fenrir' in line or 'Kore' in line:
                    try:
                        data = json.loads(line)
                        if 'tool_calls' in data:
                            for call in data['tool_calls']:
                                args = call.get('args', {})
                                out.write(str(args)[:1000] + '\n')
                                if 'ReplacementContent' in args:
                                    out.write("---REPLACEMENT---\n")
                                    out.write(str(args['ReplacementContent'])[:500] + '\n')
                                if 'ReplacementChunks' in args:
                                    out.write("---CHUNKS---\n")
                                    out.write(str(args['ReplacementChunks'])[:1000] + '\n')
                        elif 'content' in data:
                            out.write("CONTENT: " + data['content'][:500] + '\n')
                    except Exception:
                        out.write(line[:500] + '\n')
print("Searched for S.A.T.U.R.D.A.Y and voice_name")
