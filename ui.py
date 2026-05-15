import os, json, time, math, random, threading
import tkinter as tk
from collections import deque
from PIL import Image, ImageTk, ImageDraw
import sys
from pathlib import Path


def get_base_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent


BASE_DIR   = get_base_dir()
CONFIG_DIR = BASE_DIR / "config"
API_FILE   = CONFIG_DIR / "api_keys.json"

SYSTEM_NAME = "SATURDAY"
SYSTEM_DISPLAY = "S.A.T.U.R.D.A.Y"
SYSTEM_SUBTITLE = "Evaristo's Personal AI Assistant"
MODEL_BADGE = "S.A.T.U.R.D.A.Y"

C_BG     = "#0a0500"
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



import random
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


class _Fish:
    """A fish that jumps out of the ocean in a parabolic arc."""
    def __init__(self, mx, ocean_y, H):
        self.x = random.uniform(mx * 0.1, mx * 0.9)
        self.water_y = random.uniform(ocean_y + 20, H - 60)
        self.jump_h = random.uniform(30, 70)
        self.scale = random.uniform(0.6, 1.3)
        self.t = 0.0
        self.spd = random.uniform(0.015, 0.03)
        self.dir = random.choice([-1, 1])
        self.active = False
        self.cooldown = random.randint(80, 300)
        self._splash_drops = []        # [x, y, vy, life]
        self._ripples = []             # [x, y, radius, max_r, life]
        self._did_reentry_splash = False

    def maybe_spawn(self, mx, ocean_y, H):
        if self.active:
            return
        if self._splash_drops or self._ripples:
            return  # Let effects finish first
        self.cooldown -= 1
        if self.cooldown <= 0:
            self.x = random.uniform(mx * 0.1, mx * 0.9)
            self.water_y = random.uniform(ocean_y + 20, H - 60)
            self.jump_h = random.uniform(30, 70)
            self.scale = random.uniform(0.6, 1.3)
            self.dir = random.choice([-1, 1])
            self.t = 0.0
            self.active = True
            self._splash_drops = []
            self._ripples = []
            self._did_reentry_splash = False
            # Exit splash (small — fish leaving water)
            for _ in range(random.randint(2, 3)):
                self._splash_drops.append([
                    self.x + random.uniform(-6, 6),
                    self.water_y,
                    random.uniform(-2.0, -0.8),
                    random.randint(8, 15)
                ])
            # Exit ripple
            self._ripples.append([self.x, self.water_y, 0, 25 * self.scale, 25])

    def _spawn_reentry(self):
        """Create splash + ripples when fish hits the water on landing."""
        self._did_reentry_splash = True
        # Landing position
        land_x = self.x + self.dir * 30 * self.scale
        # Big splash droplets going up and out
        for _ in range(random.randint(4, 7)):
            self._splash_drops.append([
                land_x + random.uniform(-10, 10),
                self.water_y,
                random.uniform(-3.5, -1.2),
                random.randint(12, 25)
            ])
        # Expanding ripple rings
        self._ripples.append([land_x, self.water_y, 0, 35 * self.scale, 35])
        self._ripples.append([land_x, self.water_y, 0, 22 * self.scale, 28])

    def update(self):
        # Update splash droplets (always, even when inactive)
        for d in self._splash_drops:
            d[1] += d[2]
            d[2] += 0.15   # gravity
            d[3] -= 1
        self._splash_drops = [d for d in self._splash_drops if d[3] > 0]

        # Update ripples (always)
        for r in self._ripples:
            r[2] += 0.8    # expand radius
            r[4] -= 1      # life
        self._ripples = [r for r in self._ripples if r[4] > 0]

        if not self.active:
            return

        self.t += self.spd

        # Trigger re-entry splash when fish is descending back into water (t > 0.82)
        if self.t > 0.82 and not self._did_reentry_splash:
            self._spawn_reentry()

        if self.t >= 1.0:
            self.active = False
            self.cooldown = random.randint(100, 400)

    def get_pos(self):
        arc_y = self.water_y - self.jump_h * math.sin(math.pi * self.t)
        arc_x = self.x + self.dir * self.t * 30 * self.scale
        angle = math.atan2(-self.jump_h * math.pi * math.cos(math.pi * self.t),
                           self.dir * 30 * self.scale)
        return arc_x, arc_y, angle

class JarvisUI:
    def __init__(self, face_path, size=None):
        self.root = tk.Tk()
        self.root.title("S.A.T.U.R.D.A.Y - Evaristo's Personal AI Assistant")
        try:
            self.root.iconbitmap('icon.ico')
            self.root.iconphoto(True, tk.PhotoImage(file='icon.png'))
        except Exception:
            pass
        self.root.resizable(True, True)
        self.root.minsize(420, 380)
        self.root.bind("<Configure>", self._on_resize)

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        W  = min(sw, 984)
        H  = min(sh, 816)
        self.root.geometry(f"{W}x{H}+{(sw-W)//2}+{(sh-H)//2}")
        self.root.configure(bg=C_BG)

        self.W = W
        self.H = H

        self.FACE_SZ = min(int(H * 0.54), 400)
        self.FCX     = W // 2
        self.FCY     = int(H * 0.13) + self.FACE_SZ // 2

        self.birds = [_Bird(self.W, self.H) for _ in range(25)]
        self.fish  = [_Fish(self.W, int(self.H * 0.52), self.H) for _ in range(5)]
        self.speaking     = False
        self.scale        = 1.0
        self.target_scale = 1.0
        self.halo_a       = 60.0
        self.target_halo  = 60.0
        self.last_t       = time.time()
        self.tick         = 0
        self.scan_angle   = 0.0
        self.scan2_angle  = 180.0
        self.rings_spin   = [0.0, 120.0, 240.0]
        self.pulse_r      = [0.0, self.FACE_SZ * 0.26, self.FACE_SZ * 0.52]
        self.status_text  = "INITIALISING"
        self.status_blink = True

        self.typing_queue = deque()
        self.is_typing    = False

        self.muted     = False    # Mute flag — shared with main.py
        self.mic_level = 0.0     # Live mic level (0.0–1.0) from AGC
        self._mute_btn = None    # (x, y, r) for click detection

        self._face_pil         = None
        self._has_face         = False
        self._face_scale_cache = None
        self._load_face(face_path)

        self.bg = tk.Canvas(self.root, width=W, height=H,
                            bg=C_BG, highlightthickness=0)
        self.bg.place(x=0, y=0)
        self.bg.bind("<Button-1>", self._on_canvas_click)

        LW = int(W * 0.82)
        LH = max(80, int(H * 0.17))
        log_y = min(self.FCY + self.FACE_SZ // 2 + int(H * 0.08), H - LH - 36)
        self.log_frame = tk.Frame(self.root, bg=C_PANEL,
                                  highlightbackground=C_MID,
                                  highlightthickness=1)
        self.log_frame.place(x=(W - LW) // 2, y=log_y, width=LW, height=LH)
        log_fs = max(8, min(11, int(W / 90)))
        self.log_text = tk.Text(self.log_frame, fg=C_TEXT, bg=C_PANEL,
                                insertbackground=C_TEXT, borderwidth=0,
                                wrap="word", font=("Courier", log_fs), padx=10, pady=6)
        self.log_text.pack(fill="both", expand=True)
        self.log_text.configure(state="disabled")
        self.log_text.tag_config("you", foreground="#e8e8e8")
        self.log_text.tag_config("ai",  foreground=C_PRI)
        self.log_text.tag_config("sys", foreground=C_ACC2)

        self._api_key_ready = self._api_keys_exist()
        if not self._api_key_ready:
            self._show_setup_ui()

        self._animate()
        self.root.protocol("WM_DELETE_WINDOW", lambda: os._exit(0))

    def _load_face(self, path):
        FW = self.FACE_SZ
        try:
            img  = Image.open(path).convert("RGBA").resize((FW, FW), Image.LANCZOS)
            mask = Image.new("L", (FW, FW), 0)
            ImageDraw.Draw(mask).ellipse((2, 2, FW - 2, FW - 2), fill=255)
            img.putalpha(mask)
            self._face_pil = img
            self._has_face = True
        except Exception:
            self._has_face = False

    @staticmethod
    def _ac(r, g, b, a):
        f = a / 255.0
        return f"#{int(r*f):02x}{int(g*f):02x}{int(b*f):02x}"

    def _animate(self):
        self.tick += 1
        t   = self.tick
        now = time.time()

        if now - self.last_t > (0.14 if self.speaking else 0.55):
            if self.speaking:
                self.target_scale = random.uniform(1.05, 1.11)
                self.target_halo  = random.uniform(138, 182)
            else:
                self.target_scale = random.uniform(1.001, 1.007)
                self.target_halo  = random.uniform(50, 68)
            self.last_t = now

        sp = 0.35 if self.speaking else 0.16
        self.scale  += (self.target_scale - self.scale) * sp
        self.halo_a += (self.target_halo  - self.halo_a) * sp

        for i, spd in enumerate([1.2, -0.8, 1.9] if self.speaking else [0.5, -0.3, 0.82]):
            self.rings_spin[i] = (self.rings_spin[i] + spd) % 360

        self.scan_angle  = (self.scan_angle  + (2.8 if self.speaking else 1.2)) % 360
        self.scan2_angle = (self.scan2_angle + (-1.7 if self.speaking else -0.68)) % 360

        pspd  = 3.8 if self.speaking else 1.8
        limit = self.FACE_SZ * 0.72
        new_p = [r + pspd for r in self.pulse_r if r + pspd < limit]
        if len(new_p) < 3 and random.random() < (0.06 if self.speaking else 0.022):
            new_p.append(0.0)
        self.pulse_r = new_p

        if t % 40 == 0:
            self.status_blink = not self.status_blink

        self._draw()
        self.root.after(16, self._animate)

    def _on_resize(self, event):
        if event.widget == self.root:
            W, H = event.width, event.height
            if W == self.W and H == self.H:
                return
            self.W, self.H = W, H
            self.FACE_SZ = min(int(H * 0.54), 400)
            self.FCX = W // 2
            self.FCY = int(H * 0.13) + self.FACE_SZ // 2
            self._face_scale_cache = None   # Force face re-scale
            self.bg.config(width=W, height=H)

            LW = int(W * 0.82)
            LH = max(80, int(H * 0.17))
            log_y = min(self.FCY + self.FACE_SZ // 2 + int(H * 0.08), H - LH - 36)
            self.log_frame.place(x=(W - LW) // 2, y=log_y, width=LW, height=LH)

            # Recalculate font for log text based on window width
            log_fs = max(8, min(11, int(W / 90)))
            self.log_text.configure(font=("Courier", log_fs))

    def _draw(self):
        c    = self.bg
        W, H = self.W, self.H
        t    = self.tick
        FCX  = self.FCX
        FCY  = self.FCY
        FW   = self.FACE_SZ
        c.delete("all")
        
        suny = int(H * 0.52)
        
        # DKC2 Sky Gradient
        for y in range(0, suny, 4):
            ratio = y / suny
            if ratio < 0.33:
                r_ratio = ratio / 0.33
                r = int(10 + (110 - 10) * r_ratio)
                g = int(4 + (18 - 4) * r_ratio)
                b = int(48 + (105 - 48) * r_ratio)
            elif ratio < 0.66:
                r_ratio = (ratio - 0.33) / 0.33
                r = int(110 + (185 - 110) * r_ratio)
                g = int(18 + (28 - 18) * r_ratio)
                b = int(105 + (88 - 105) * r_ratio)
            else:
                r_ratio = (ratio - 0.66) / 0.34
                r = int(185 + (230 - 185) * r_ratio)
                g = int(28 + (120 - 28) * r_ratio)
                b = int(88 + (20 - 88) * r_ratio)
            color = f"#{r:02x}{g:02x}{b:02x}"
            c.create_rectangle(0, y, W, y+4, fill=color, outline="")

        # Draw deep dark ocean
        c.create_rectangle(0, suny, W, H, fill="#050208", outline="")

        # Draw DKC2-style tech ocean waves (HORIZONTAL)
        for y in range(suny, H, 14):
            wave_a = int(120 * ((y - suny)/(H - suny)))
            pts = []
            amp = 2 + (y - suny) / 20.0
            freq = 0.01 + (H - y) * 0.0001
            phase = t * 0.1
            for x in range(0, W + 20, 20):
                y_w = y + math.sin(x * freq + phase) * amp
                pts.extend([x, y_w])
            c.create_line(pts, fill=self._ac(200, 80, 20, wave_a), width=1, smooth=True)

        # Draw jumping fish
        for f in self.fish:
            f.maybe_spawn(W, suny, H)
            f.update()
            if f.active:
                fx, fy, fa = f.get_pos()
                s = 8 * f.scale
                cos_a = math.cos(fa)
                sin_a = math.sin(fa)
                # Fish body points (teardrop/fish shape)
                raw = [
                    ( s * 1.4,  0),         # nose
                    ( s * 0.6,  s * 0.35),   # upper body
                    (-s * 0.4,  s * 0.25),   # mid body
                    (-s * 1.2,  s * 0.55),   # upper tail
                    (-s * 1.6,  s * 0.15),   # tail tip top
                    (-s * 1.2,  0),           # tail center
                    (-s * 1.6, -s * 0.15),   # tail tip bot
                    (-s * 1.2, -s * 0.55),   # lower tail
                    (-s * 0.4, -s * 0.25),   # mid body
                    ( s * 0.6, -s * 0.35),   # lower body
                ]
                # Rotate and translate
                pts = []
                for rx, ry in raw:
                    px = fx + rx * cos_a - ry * sin_a
                    py = fy + rx * sin_a + ry * cos_a
                    pts.extend([px, py])
                # Color: warm amber silhouette matching the sunset
                fish_a = min(255, int(180 - 80 * abs(f.t - 0.5)))
                c.create_polygon(pts, fill=self._ac(220, 120, 30, fish_a),
                                 outline=self._ac(255, 160, 0, fish_a // 2),
                                 smooth=True)
                # Small eye dot
                ex = fx + s * 0.9 * cos_a
                ey = fy + s * 0.9 * sin_a
                c.create_oval(ex-1, ey-1, ex+1, ey+1,
                              fill=self._ac(255, 220, 100, fish_a), outline="")
                # Dorsal fin
                fin = [
                    (s * 0.2,  0),
                    (0,       -s * 0.45 * f.dir),
                    (-s * 0.4, 0),
                ]
                fin_pts = []
                for rx, ry in fin:
                    px = fx + rx * cos_a - ry * sin_a
                    py = fy + rx * sin_a + ry * cos_a
                    fin_pts.extend([px, py])
                c.create_polygon(fin_pts, fill=self._ac(200, 100, 20, fish_a),
                                 outline="", smooth=True)
            # Draw splash droplets (even after fish deactivates, until they fade)
            for d in f._splash_drops:
                da = min(255, d[3] * 12)
                dr = max(1, int(2 * f.scale))
                c.create_oval(d[0]-dr, d[1]-dr, d[0]+dr, d[1]+dr,
                              fill=self._ac(200, 130, 50, da), outline="")
            # Draw expanding ripple rings on water surface
            for rp in f._ripples:
                rx, ry, rr, rmx, rl = rp
                if rr < 2:
                    continue
                rip_a = max(0, int(140 * (rl / max(1, rmx))))
                # Elliptical ripple (wider than tall — perspective on water)
                c.create_oval(rx - rr, ry - rr * 0.3,
                              rx + rr, ry + rr * 0.3,
                              outline=self._ac(220, 140, 40, rip_a),
                              width=max(1, int(1.5 * f.scale)), fill="")

        # Draw Birds (realistic seagull silhouettes - The Neighbourhood style)
        for b in self.birds:
            b.update(W)
            bx, by = b.x, b.y
            s = b.scale * 12
            flap = math.sin(b.t) * 0.45
            # Left wing: smooth downward curve from tip to body
            lw = [
                bx - s * 1.1, by - s * 0.5 * (1 + flap),
                bx - s * 0.7, by - s * 0.35 * (1 + flap * 0.7),
                bx - s * 0.3, by - s * 0.08,
                bx,           by,
            ]
            # Right wing: mirror
            rw = [
                bx,           by,
                bx + s * 0.3, by - s * 0.08,
                bx + s * 0.7, by - s * 0.35 * (1 + flap * 0.7),
                bx + s * 1.1, by - s * 0.5 * (1 + flap),
            ]
            c.create_line(lw, fill="#000000", width=max(2, int(s * 0.15)), smooth=True)
            c.create_line(rw, fill="#000000", width=max(2, int(s * 0.15)), smooth=True)
            
        # ══════════ JARVIS-STYLE AMBER HUD ══════════
        # --- Color scheme shifts when muted ---
        if self.muted:
            hud_r, hud_g, hud_b = 255, 60, 40       # Red tint
            hud_r2, hud_g2, hud_b2 = 200, 40, 30
            hud_r3, hud_g3, hud_b3 = 255, 80, 50
            core_r, core_g, core_b = 255, 50, 30
            dot_col = "#ff4422"
        else:
            hud_r, hud_g, hud_b = 255, 170, 0       # Normal amber
            hud_r2, hud_g2, hud_b2 = 255, 140, 0
            hud_r3, hud_g3, hud_b3 = 255, 160, 0
            core_r, core_g, core_b = 255, 170, 0
            dot_col = "#ffaa00"

        # --- Outer ring: thick solid band with dense tick marks ---
        R_outer = int(FW * 0.52)
        R_inner = int(FW * 0.48)
        ha = min(255, int(self.halo_a * 1.8))
        # --- Semi-transparent dark fill inside the HUD circle ---
        fill_r = int(FW * 0.51)
        c.create_oval(FCX - fill_r, FCY - fill_r, FCX + fill_r, FCY + fill_r,
                      fill=self._ac(5, 3, 15, 160), outline="")
        # Thick outer band
        c.create_oval(FCX-R_outer, FCY-R_outer, FCX+R_outer, FCY+R_outer,
                      outline=self._ac(hud_r, hud_g, hud_b, ha), width=max(3, int(FW*0.02)))
        c.create_oval(FCX-R_inner, FCY-R_inner, FCX+R_inner, FCY+R_inner,
                      outline=self._ac(hud_r2, hud_g2, hud_b2, ha//2), width=2)

        # Dense tick marks on the outer ring (like a clock face)
        for deg in range(0, 360, 3):
            rad = math.radians(deg)
            if deg % 30 == 0:
                r_out, r_in, w = R_outer + 4, R_inner + 2, 2
            elif deg % 15 == 0:
                r_out, r_in, w = R_outer, R_inner + int(FW*0.015), 2
            else:
                r_out, r_in, w = R_outer - 1, R_outer - int(FW*0.02), 1
            c.create_line(FCX + r_out*math.cos(rad), FCY - r_out*math.sin(rad),
                          FCX + r_in*math.cos(rad),  FCY - r_in*math.sin(rad),
                          fill=self._ac(hud_r, hud_g, hud_b, ha), width=w)

        # Small dots at cardinal positions
        for deg in [0, 90, 180, 270]:
            rad = math.radians(deg)
            dx = FCX + int(R_outer * 1.06 * math.cos(rad))
            dy = FCY - int(R_outer * 1.06 * math.sin(rad))
            dr = max(2, int(FW * 0.012))
            c.create_oval(dx-dr, dy-dr, dx+dr, dy+dr, fill=dot_col, outline="")

        # --- Middle ring: thick segmented arcs (rotating) ---
        R_mid = int(FW * 0.42)
        mid_w = max(6, int(FW * 0.035))
        for idx, (arc_len, gap_len) in enumerate([(80, 40), (50, 30)]):
            base = self.rings_spin[idx]
            a_v = max(0, min(255, int(self.halo_a * (1.2 - idx*0.3))))
            col = self._ac(hud_r3, hud_g3, hud_b3, a_v)
            rm = R_mid - idx * int(FW * 0.06)
            for s in range(360 // (arc_len + gap_len)):
                st = (base + s * (arc_len + gap_len)) % 360
                c.create_arc(FCX-rm, FCY-rm, FCX+rm, FCY+rm,
                             start=st, extent=arc_len,
                             outline=col, width=mid_w - idx*2, style="arc")

        # --- Inner ring: thinner segmented arcs (counter-rotating) ---
        R_in2 = int(FW * 0.30)
        in_w = max(3, int(FW * 0.018))
        base3 = self.rings_spin[2]
        a3 = max(0, min(255, int(self.halo_a * 0.9)))
        col3 = self._ac(hud_r2, hud_g2, hud_b2, a3)
        for s in range(4):
            st = (base3 + s * 90) % 360
            c.create_arc(FCX-R_in2, FCY-R_in2, FCX+R_in2, FCY+R_in2,
                         start=st, extent=55, outline=col3, width=in_w, style="arc")

        # --- Scanner sweep arcs (bright, fast) ---
        sr = int(FW * 0.46)
        scan_a = min(255, int(self.halo_a * 1.6))
        ext = 80 if self.speaking else 50
        c.create_arc(FCX-sr, FCY-sr, FCX+sr, FCY+sr,
                     start=self.scan_angle, extent=ext,
                     outline=self._ac(hud_r3, hud_g2+40, hud_b3, scan_a), width=max(4, int(FW*0.022)), style="arc")
        c.create_arc(FCX-sr, FCY-sr, FCX+sr, FCY+sr,
                     start=self.scan2_angle, extent=ext//2,
                     outline=self._ac(hud_r2, hud_g2-40, 0, scan_a//2), width=3, style="arc")

        # --- Pulse rings expanding outward ---
        for pr in self.pulse_r:
            pa = max(0, int(180 * (1.0 - pr / (FW * 0.72))))
            ri = int(pr)
            c.create_oval(FCX-ri, FCY-ri, FCX+ri, FCY+ri,
                          outline=self._ac(hud_r, hud_g, hud_b, pa), width=2)

        # --- Crosshairs ---
        ch_r = int(FW * 0.50)
        ch_gap = int(FW * 0.18)
        ch_c = self._ac(hud_r, hud_g, hud_b, int(self.halo_a * 0.5))
        for x1,y1,x2,y2 in [(FCX-ch_r,FCY,FCX-ch_gap,FCY),(FCX+ch_gap,FCY,FCX+ch_r,FCY),
                             (FCX,FCY-ch_r,FCX,FCY-ch_gap),(FCX,FCY+ch_gap,FCX,FCY+ch_r)]:
            c.create_line(x1,y1,x2,y2, fill=ch_c, width=1)

        # --- Corner brackets ---
        blen = max(18, int(FW * 0.07))
        bc = self._ac(hud_r, hud_g, hud_b, 200)
        hl=FCX-FW//2; hr=FCX+FW//2; ht_=FCY-FW//2; hb_=FCY+FW//2
        for bx,by,sdx,sdy in [(hl,ht_,1,1),(hr,ht_,-1,1),(hl,hb_,1,-1),(hr,hb_,-1,-1)]:
            c.create_line(bx,by,bx+sdx*blen,by, fill=bc, width=2)
            c.create_line(bx,by,bx,by+sdy*blen, fill=bc, width=2)

        # --- Glowing center core ---
        orb_r = int(FW * 0.22 * self.scale)
        for i in range(8, 0, -1):
            r2 = int(orb_r * i / 8)
            frac = i / 8
            ga = max(0, min(255, int(self.halo_a * 1.5 * frac)))
            c.create_oval(FCX-r2, FCY-r2, FCX+r2, FCY+r2,
                          fill=self._ac(core_r, core_g, core_b, ga), outline="")

        # --- Center text ---
        txt_a = min(255, int(self.halo_a * 3))
        txt_fs = max(11, int(FW * 0.065))
        if self.muted:
            # Show S.A.T.U.R.D.A.Y with MIC OFF indicator
            c.create_text(FCX, FCY - int(FW * 0.04), text=SYSTEM_DISPLAY,
                          fill=self._ac(255, 180, 170, txt_a),
                          font=("Courier", txt_fs, "bold"))
            # Pulsing "MIC OFF" text below
            mic_off_a = min(255, int(140 + 115 * math.sin(t * 0.15)))
            c.create_text(FCX, FCY + int(FW * 0.06), text="\u25cf MIC OFF",
                          fill=self._ac(255, 60, 40, mic_off_a),
                          font=("Courier", max(9, int(FW * 0.045)), "bold"))
        else:
            c.create_text(FCX, FCY - int(FW * 0.04), text=SYSTEM_DISPLAY,
                          fill=self._ac(255, 245, 210, txt_a),
                          font=("Courier", txt_fs, "bold"))
            # Subtle "LISTENING" below when mic is active
            if self.mic_level > 0.03:
                lis_a = min(255, int(60 + self.mic_level * 195))
                c.create_text(FCX, FCY + int(FW * 0.06), text="\u25cf LISTENING",
                              fill=self._ac(255, 200, 50, lis_a),
                              font=("Courier", max(8, int(FW * 0.04)), "bold"))
        # Subtle horizontal line through center text
        line_w = int(FW * 0.28)
        c.create_line(FCX - line_w, FCY, FCX + line_w, FCY,
                      fill=self._ac(hud_r, hud_g, hud_b, txt_a // 4), width=1)

        # ── Responsive Header ──
        HDR = max(36, int(H * 0.07))
        hdr_title_fs = max(10, min(16, int(W / 65)))
        hdr_sub_fs   = max(7, min(10, int(W / 110)))
        hdr_badge_fs = max(7, min(9, int(W / 115)))
        hdr_clock_fs = max(8, min(12, int(W / 85)))

        c.create_rectangle(0, 0, W, HDR, fill="#0a0500", outline="")
        c.create_line(0, HDR, W, HDR, fill=C_MID, width=2)
        # Title - centered, clean
        c.create_text(W // 2, int(HDR * 0.36), text=SYSTEM_DISPLAY,
                      fill=C_PRI, font=("Courier", hdr_title_fs, "bold"))
        # Subtitle - neatly below
        c.create_text(W // 2, int(HDR * 0.72), text=SYSTEM_SUBTITLE,
                      fill=C_MID, font=("Courier", hdr_sub_fs))
        # Left badge
        c.create_text(12, int(HDR * 0.52), text="◆ " + MODEL_BADGE,
                      fill=C_ACC2, font=("Courier", hdr_badge_fs, "bold"), anchor="w")
        # Clock - right side
        c.create_text(W - 12, int(HDR * 0.52), text=time.strftime("%H:%M:%S"),
                      fill=C_PRI, font=("Courier", hdr_clock_fs, "bold"), anchor="e")


        # ── Responsive Status + Waveform ──
        status_fs = max(8, min(11, int(W / 90)))
        sy = FCY + FW // 2 + max(20, int(H * 0.04))
        if self.speaking:
            stat, sc = "● SPEAKING", C_ACC
        else:
            sym = "●" if self.status_blink else "○"
            stat, sc = f"{sym} {self.status_text}", C_PRI

        c.create_text(W // 2, sy, text=stat,
                      fill=sc, font=("Courier", status_fs, "bold"))

        wy = sy + max(14, int(H * 0.022))
        bw = max(4, int(W / 120))
        N  = max(8, min(40, W // (bw + 1)))
        BH = max(8, int(H * 0.025))
        total_w = N * bw
        wx0 = (W - total_w) // 2
        for i in range(N):
            if self.speaking:
                hb = random.randint(3, BH)
            else:
                base = max(3, int(self.mic_level * BH * 0.8))
                hb = int(base + 2 * math.sin(t * 0.08 + i * 0.55))
                hb = max(2, min(BH, hb))
            col = (C_PRI if hb > BH * 0.6 else C_MID) if self.speaking else (C_PRI if self.mic_level > 0.05 else C_DIM)
            bx  = wx0 + i * bw
            c.create_rectangle(bx, wy + BH - hb, bx + bw - 1, wy + BH,
                                fill=col, outline="")

        # ── Responsive Footer ──
        ftr_h = max(20, int(H * 0.035))
        ftr_fs = max(6, min(8, int(W / 130)))
        c.create_rectangle(0, H - ftr_h, W, H, fill="#00080d", outline="")
        c.create_line(0, H - ftr_h, W, H - ftr_h, fill=C_DIM, width=1)
        c.create_text(W // 2, H - ftr_h // 2, fill=C_DIM, font=("Courier", ftr_fs),
                      text="NECTAR INDUSTRIES  · CLASSIFIED  ·  S.A.T.U.R.D.A.Y")

    def write_log(self, text: str):
        self.typing_queue.append(text)
        tl = text.lower()
        self.status_text = ("PROCESSING" if tl.startswith("you:")
                            else "RESPONDING" if (tl.startswith("ai:") or tl.startswith("s.a.t.u.r.d.a.y:"))
                            else self.status_text)
        if not self.is_typing:
            self._start_typing()

    def _start_typing(self):
        if not self.typing_queue:
            self.is_typing = False
            if not self.speaking:
                self.status_text = "ONLINE"
            return
        self.is_typing = True
        text = self.typing_queue.popleft()
        tl   = text.lower()
        tag  = "you" if tl.startswith("you:") else "ai" if (tl.startswith("ai:") or tl.startswith("s.a.t.u.r.d.a.y:")) else "sys"
        self.log_text.configure(state="normal")
        self._type_char(text, 0, tag)

    def _type_char(self, text, i, tag):
        if i < len(text):
            self.log_text.insert(tk.END, text[i], tag)
            self.log_text.see(tk.END)
            self.root.after(8, self._type_char, text, i + 1, tag)
        else:
            self.log_text.insert(tk.END, "\n")
            self.log_text.configure(state="disabled")
            self.root.after(25, self._start_typing)

    def start_speaking(self):
        self.speaking    = True
        self.status_text = "SPEAKING"

    def stop_speaking(self):
        self.speaking    = False
        self.status_text = "ONLINE"

    def _on_canvas_click(self, event):
        """Toggle mute when clicking the SATURDAY HUD circle."""
        dx = event.x - self.FCX
        dy = event.y - self.FCY
        hud_r = int(self.FACE_SZ * 0.52)
        if dx * dx + dy * dy <= hud_r * hud_r:
            self.muted = not self.muted

    def _api_keys_exist(self):
        return API_FILE.exists()

    def wait_for_api_key(self):
        """Block until API key is saved (called from main thread before starting JARVIS)."""
        while not self._api_key_ready:
            time.sleep(0.1)

    def _show_setup_ui(self):
        self.setup_frame = tk.Frame(
            self.root, bg="#00080d",
            highlightbackground=C_PRI, highlightthickness=1
        )
        self.setup_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(self.setup_frame, text="◈  INITIALISATION REQUIRED",
                 fg=C_PRI, bg="#00080d", font=("Courier", 13, "bold")).pack(pady=(18, 4))
        tk.Label(self.setup_frame,
                 text="Enter your Gemini API key to boot S.A.T.U.R.D.A.Y.",
                 fg=C_MID, bg="#00080d", font=("Courier", 9)).pack(pady=(0, 10))

        tk.Label(self.setup_frame, text="GEMINI API KEY",
                 fg=C_DIM, bg="#00080d", font=("Courier", 9)).pack(pady=(8, 2))
        self.gemini_entry = tk.Entry(
            self.setup_frame, width=52, fg=C_TEXT, bg="#000d12",
            insertbackground=C_TEXT, borderwidth=0, font=("Courier", 10), show="*"
        )
        self.gemini_entry.pack(pady=(0, 4))

        tk.Button(
            self.setup_frame, text="▸  INITIALISE SYSTEMS",
            command=self._save_api_keys, bg=C_BG, fg=C_PRI,
            activebackground="#003344", font=("Courier", 10),
            borderwidth=0, pady=8
        ).pack(pady=14)

    def _save_api_keys(self):
        gemini = self.gemini_entry.get().strip()
        if not gemini:
            return
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(API_FILE, "w", encoding="utf-8") as f:
            json.dump({"gemini_api_key": gemini}, f, indent=4)
        self.setup_frame.destroy()
        self._api_key_ready = True
        self.status_text = "ONLINE"
        self.write_log("SYS: Systems initialised. S.A.T.U.R.D.A.Y online.")