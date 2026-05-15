import re

with open("ui.py", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Icons and Title
content = content.replace('self.root.title("J.A.R.V.I.S — MARK XXX")', 'self.root.title("S.A.T.U.R.D.A.Y - Evaristo\'s Personal AI Assistant")')
# If icon.ico exists, we can add icon code
icon_code = """        self.root.title("S.A.T.U.R.D.A.Y - Evaristo's Personal AI Assistant")
        try:
            self.root.iconbitmap('icon.ico')
            import tkinter as tk
            self.root.iconphoto(True, tk.PhotoImage(file='icon.png'))
        except Exception:
            pass"""
content = content.replace('self.root.title("S.A.T.U.R.D.A.Y - Evaristo\'s Personal AI Assistant")', icon_code)

# 2. Constants
content = content.replace('SYSTEM_NAME = "J.A.R.V.I.S"', 'SYSTEM_NAME = "SATURDAY"\nSYSTEM_DISPLAY = "S.A.T.U.R.D.A.Y"\nSYSTEM_SUBTITLE = "Evaristo\'s Personal AI Assistant"')
content = content.replace('MODEL_BADGE = "MARK XXX"', 'MODEL_BADGE = "S.A.T.U.R.D.A.Y"')

colors_old = """C_BG     = "#000000"
C_PRI    = "#00d4ff"
C_MID    = "#007a99"
C_DIM    = "#003344"
C_DIMMER = "#001520"
C_ACC    = "#ff6600"
C_ACC2   = "#ffcc00"
C_TEXT   = "#8ffcff"
C_PANEL  = "#010c10"
C_GREEN  = "#00ff88"
C_RED    = "#ff3333\""""

colors_new = """C_BG     = "#0a0500"
C_PRI    = "#ffcc00"
C_MID    = "#ff8800"
C_DIM    = "#cc5500"
C_DIMMER = "#331100"
C_ACC    = "#ff3300"
C_ACC2   = "#ffaa00"
C_TEXT   = "#ffddaa"
C_PANEL  = "#1a0a00"
C_GREEN  = "#00ff88"
C_RED    = "#ff3333"
"""
if 'C_BG     = "#000000"' in content:
    content = content.replace(colors_old, colors_new)

# Add Birds logic
bird_code = """import random
import math

def _fsin(t): return math.sin(t)
def _fcos(t): return math.cos(t)

class _Bird:
    def __init__(self, mx, my):
        self.x = random.uniform(0, mx)
        self.y = random.uniform(my * 0.15, my * 0.38)
        self.spd = random.uniform(0.3, 0.9)
        self.scale = random.uniform(0.5, 1.2)
        self.flap_spd = random.uniform(0.1, 0.25)
        self.t = random.uniform(0, 100)
    
    def update(self, mx):
        self.x += self.spd
        self.t += self.flap_spd
        if self.x > mx + 20:
            self.x = -20
            self.y = random.uniform(mx * 0.15, mx * 0.38)
"""

if "_Bird" not in content:
    content = content.replace("class JarvisUI:", bird_code + "\nclass JarvisUI:")
    
# Initialize birds in __init__
init_birds = """        self.birds = [_Bird(self.W, self.H) for _ in range(10)]
        self.speaking     = False"""
content = content.replace("        self.speaking     = False", init_birds)

# Replace the grid drawing with sunset drawing
draw_old = """        c.delete("all")

        for x in range(0, W, 44):
            for y in range(0, H, 44):
                c.create_rectangle(x, y, x+1, y+1, fill=C_DIMMER, outline="")"""
                
draw_new = """        c.delete("all")
        
        sunx = W // 2
        suny = int(H * 0.52)
        sun_r = int(W * 0.12)
        sp = 0.92 + 0.08 * math.sin(t * 0.05)
        
        # Draw sky gradient / sun glow
        for i in range(5, 0, -1):
            gr = int(sun_r * 2.5 * i / 5 * sp)
            alpha = int(40 / i)
            c.create_oval(sunx-gr, suny-gr, sunx+gr, suny+gr, fill="", outline=self._ac(255, 100, 0, alpha), width=15)
            
        # Draw Sun
        c.create_oval(sunx-sun_r, suny-sun_r, sunx+sun_r, suny+sun_r, fill=self._ac(255,200,0,180), outline="")

        # Draw tech ocean waves
        for y in range(suny, H, 18):
            wave_a = int(120 * ((y - suny)/(H - suny)))
            w_off = math.sin(t * 0.02 + y * 0.05) * 20
            c.create_line(0, y+w_off, W, y+w_off, fill=self._ac(255, 136, 0, wave_a), width=1)
            
        # Draw Birds
        for b in self.birds:
            b.update(W)
            bx, by = b.x, b.y
            s = b.scale * 6
            fy = math.sin(b.t) * s * 0.8
            pts = [bx-s, by-s*0.5+fy, bx, by, bx+s, by-s*0.5+fy, bx, by+s*0.2]
            c.create_polygon(pts, fill=self._ac(50, 10, 0, 200), outline="")
"""
content = content.replace(draw_old, draw_new)

# Update texts
content = content.replace('text=SYSTEM_NAME', 'text=SYSTEM_DISPLAY')

with open("ui.py", "w", encoding="utf-8") as f:
    f.write(content)

# Update Voice
with open("main.py", "r", encoding="utf-8") as f:
    main_c = f.read()
main_c = main_c.replace('voice_name="Charon"', 'voice_name="Puck"')
with open("main.py", "w", encoding="utf-8") as f:
    f.write(main_c)

print("Aesthetic recovery complete.")
