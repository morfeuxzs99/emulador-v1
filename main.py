# Ritmada Arcade - Desktop (PySide6 + EmulatorJS)
# Complete professional build: library, covers, profiles, themes, packaged.
import json, os, sys, mimetypes, threading, urllib.parse, urllib.request, subprocess, time, hashlib, re, shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime

from PySide6.QtCore import QUrl, Qt, QSize, QTimer, QThread, Signal, QObject
from PySide6.QtGui import QColor, QPalette, QPixmap, QKeySequence, QShortcut, QDesktopServices
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QListWidget, QListWidgetItem,
    QLineEdit, QComboBox, QMessageBox, QFrame, QSizePolicy,
    QStatusBar, QMenu, QAbstractItemView, QDialog, QFormLayout,
    QDialogButtonBox, QCheckBox, QSlider, QTabWidget, QInputDialog, QScrollArea
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings

def is_frozen():
    return getattr(sys, "frozen", False)

def runtime_base_dir() -> Path:
    return Path(sys.executable).resolve().parent if is_frozen() else Path(__file__).resolve().parent

def bundle_dir() -> Path:
    if is_frozen() and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent

APP_NAME = "Ritmada Arcade"
BASE_DIR = runtime_base_dir()
BUNDLE_DIR = bundle_dir()
APP_DIR = BUNDLE_DIR / "app"
LIB_DIR = BASE_DIR / "library"
BIOS_DIR = BASE_DIR / "bios"
ROMS_DIR = BASE_DIR / "roms"
COVERS_DIR = BASE_DIR / "covers"
PROFILES_DIR = BASE_DIR / "profiles"
LIB_FILE = LIB_DIR / "library.json"
CONFIG_FILE = BASE_DIR / "config.json"

SYSTEMS = {
    "auto": "Detectar automaticamente",
    "nes": "NES", "snes": "Super Nintendo (SNES)", "gb": "Game Boy", "gbc": "Game Boy Color",
    "gba": "Game Boy Advance", "nds": "Nintendo DS", "n64": "Nintendo 64",
    "segaMD": "Mega Drive / Genesis", "segaMS": "Master System", "segaGG": "Game Gear",
    "segaSaturn": "Sega Saturn", "psx": "PlayStation 1", "ps2": "PlayStation 2 (PCSX2)", "psp": "PSP",
    "pce": "PC Engine / TurboGrafx-16", "atari2600": "Atari 2600", "atari7800": "Atari 7800",
    "arcade": "Arcade (MAME/FBNeo)",
}
EXT_TO_CORE = {
    ".nes":"nes",".sfc":"snes",".smc":"snes",".gb":"gb",".gbc":"gbc",".gba":"gba",
    ".nds":"nds",".n64":"n64",".z64":"n64",".v64":"n64",".md":"segaMD",".gen":"segaMD",
    ".smd":"segaMD",".sms":"segaMS",".gg":"segaGG",".bin":"psx",".iso":"psx",".cue":"psx",
    ".chd":"psx",".pbp":"psp",".pce":"pce",".a26":"atari2600",".a78":"atari7800",".zip":"arcade",".7z":"arcade",
    ".cso":"ps2",".elf":"ps2",".m3u":"ps2",
}
CORE_LABELS = {
    "nes":"NES","snes":"SNES","gb":"Game Boy","gbc":"GB Color","gba":"GBA","nds":"Nintendo DS",
    "n64":"Nintendo 64","segaMD":"Mega Drive","segaMS":"Master System","segaGG":"Game Gear",
    "segaSaturn":"Saturn","psx":"PlayStation 1","ps2":"PlayStation 2","psp":"PSP","pce":"PC Engine",
    "atari2600":"Atari 2600","atari7800":"Atari 7800","arcade":"Arcade",
}
CORE_TO_THUMB_SYSTEM = {
    "nes":"Nintendo - Nintendo Entertainment System","snes":"Nintendo - Super Nintendo Entertainment System",
    "gb":"Nintendo - Game Boy","gbc":"Nintendo - Game Boy Color","gba":"Nintendo - Game Boy Advance",
    "nds":"Nintendo - Nintendo DS","n64":"Nintendo - Nintendo 64","segaMD":"Sega - Mega Drive - Genesis",
    "segaMS":"Sega - Master System - Mark III","segaGG":"Sega - Game Gear","segaSaturn":"Sega - Saturn",
    "psx":"Sony - PlayStation","ps2":"Sony - PlayStation 2","psp":"Sony - PlayStation Portable","pce":"NEC - PC Engine - TurboGrafx 16",
    "atari2600":"Atari - 2600","atari7800":"Atari - 7800","arcade":"MAME",
}
ROM_FILTER = "ROMs (*.nes *.sfc *.smc *.gb *.gbc *.gba *.nds *.n64 *.z64 *.v64 *.md *.gen *.smd *.sms *.gg *.bin *.iso *.cue *.chd *.pbp *.pce *.a26 *.a78 *.zip *.7z *.cso *.elf *.m3u *.gz);;PS2 (*.iso *.chd *.cso *.bin *.elf *.m3u *.gz);;Todos os arquivos (*.*)"

DEFAULT_CONFIG = {"theme":"classic","scanlines":True,"auto_cover":True,"volume":0.8,"mute":False,"shader":"","aspect_ratio":"core","active_profile":"padrao","pcsx2_path":"","pcsx2_fullscreen":False}
THEMES = {
    "classic":      {"name":"Clássico (Retro)", "accent":"#f2d16b","accent2":"#d4a93a","bg":"#1a1a2e","sidebar":"#16213e","surface":"#1f2b47","line":"#3a4a6a","text":"#f0ead6","muted":"#aab3c5"},
    "arcade_green": {"name":"Arcade Green","accent":"#7ef0c0","accent2":"#4ad6a3","bg":"#0b0f17","sidebar":"#101722","surface":"#151d2b","line":"#2a3650","text":"#e8edf5","muted":"#93a4bc"},
    "neon_purple":  {"name":"Neon Purple", "accent":"#c79bff","accent2":"#9a6dff","bg":"#0d0a14","sidebar":"#151022","surface":"#1c1530","line":"#3a2d5a","text":"#f0eaff","muted":"#a89bc2"},
    "retro_amber":  {"name":"Retro Amber", "accent":"#ffcc66","accent2":"#f0a83a","bg":"#120f0a","sidebar":"#1a1610","surface":"#231d14","line":"#4a3f2a","text":"#f7f0e3","muted":"#b8a98f"},
    "ice_blue":     {"name":"Ice Blue",    "accent":"#7fd7ff","accent2":"#58b7ea","bg":"#090d12","sidebar":"#0f1620","surface":"#151e2a","line":"#2a3d52","text":"#eaf4ff","muted":"#95aabc"},
}
DEFAULT_PROFILE = {"name":"Padrão (Teclado)","type":"keyboard","description":"Setas + Z/X/A/S + Enter/Shift",
    "keys":{"up":"ArrowUp","down":"ArrowDown","left":"ArrowLeft","right":"ArrowRight","a":"KeyZ","b":"KeyX","x":"KeyA","y":"KeyS","l":"KeyQ","r":"KeyE","start":"Enter","select":"ShiftRight","l2":"KeyR","r2":"KeyT","l3":"Digit1","r3":"Digit2"}}
ARCADE_PROFILE = {"name":"Arcade (WASD)","type":"keyboard","description":"WASD + J/K/U/I + Enter/Shift",
    "keys":{"up":"KeyW","down":"KeyS","left":"KeyA","right":"KeyD","a":"KeyJ","b":"KeyK","x":"KeyU","y":"KeyI","l":"KeyQ","r":"KeyE","start":"Enter","select":"ShiftRight","l2":"Digit1","r2":"Digit2","l3":"Digit3","r3":"Digit4"}}
GAMEPAD_PROFILE = {"name":"Gamepad (Padrão)","type":"gamepad","description":"Mapeamento padrão do navegador. Conecte o controle antes de iniciar.", "keys": DEFAULT_PROFILE["keys"].copy()}
BUTTON_LABELS = [("up","Cima"),("down","Baixo"),("left","Esquerda"),("right","Direita"),("a","A"),("b","B"),("x","X"),("y","Y"),("l","L1"),("r","R1"),("l2","L2"),("r2","R2"),("start","Start"),("select","Select"),("l3","L3"),("r3","R3")]
# ---------- helpers ----------
def ensure_dirs():
    for d in (LIB_DIR, BIOS_DIR, ROMS_DIR, COVERS_DIR, PROFILES_DIR, (BUNDLE_DIR / "app")):
        d.mkdir(parents=True, exist_ok=True)
    if not LIB_FILE.exists(): LIB_FILE.write_text("[]", encoding="utf-8")
    if not CONFIG_FILE.exists(): CONFIG_FILE.write_text(json.dumps(DEFAULT_CONFIG, ensure_ascii=False, indent=2), encoding="utf-8")
    for name, prof in [("padrao", DEFAULT_PROFILE), ("arcade_wasd", ARCADE_PROFILE), ("gamepad", GAMEPAD_PROFILE)]:
        p = PROFILES_DIR / f"{name}.json"
        if not p.exists(): p.write_text(json.dumps(prof, ensure_ascii=False, indent=2), encoding="utf-8")

def load_json_file(path: Path, default):
    try: return json.loads(path.read_text(encoding="utf-8"))
    except Exception: return default

def save_json_file(path: Path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def load_config():
    ensure_dirs(); cfg = DEFAULT_CONFIG.copy(); data = load_json_file(CONFIG_FILE, {})
    if isinstance(data, dict): cfg.update(data)
    return cfg

def save_config(cfg):
    ensure_dirs(); save_json_file(CONFIG_FILE, cfg)

def _looks_like_ps2_iso(path: Path) -> bool:
    try:
        size = path.stat().st_size
        # PS2 DVDs are usually > 100MB; PS1 can be big too but check content
        with open(path, 'rb') as f:
            # scan some chunks for PS2 markers
            chunk = f.read(2 * 1024 * 1024)
            hay = chunk.upper()
            if b'BOOT2' in hay or b'PLAYSTATION2' in hay or b'PS2DVD' in hay:
                return True
            # also check later sector area
            f.seek(0x8000)
            hay2 = f.read(2 * 1024 * 1024).upper()
            if b'BOOT2' in hay2 or b'PLAYSTATION2' in hay2:
                return True
        # big iso/cso with no ps1 marker heuristic: prefer ps2 when > 700MB
        if size > 700 * 1024 * 1024 and path.suffix.lower() in ('.iso',):
            return True
    except Exception:
        pass
    return False

def detect_core(path, selected="auto"):
    if selected and selected != "auto": return selected
    ext = Path(path).suffix.lower()
    if ext in ('.iso', '.bin', '.chd', '.cso'):
        try:
            if _looks_like_ps2_iso(Path(path)):
                return 'ps2'
        except Exception:
            pass
        # .bin/.chd/.iso default to psx (user can override via system combo)
        if ext in ('.bin', '.iso', '.chd'):
            return 'psx'
        return EXT_TO_CORE.get(ext)
    return EXT_TO_CORE.get(ext)

def load_library():
    ensure_dirs(); data = load_json_file(LIB_FILE, []); out = []
    if isinstance(data, list):
        for g in data:
            if isinstance(g, dict) and g.get("path"):
                g.setdefault("id", hashlib.md5(g["path"].encode("utf-8","ignore")).hexdigest()[:12])
                g.setdefault("name", Path(g["path"]).stem)
                g.setdefault("core", detect_core(g["path"]) or "nes")
                g.setdefault("favorite", False); g.setdefault("plays", 0)
                g.setdefault("lastPlayed", None); g.setdefault("addedAt", None); g.setdefault("cover", "")
                out.append(g)
    return out

def save_library(items): ensure_dirs(); save_json_file(LIB_FILE, items)

def load_profiles():
    ensure_dirs(); profiles = {}
    for p in sorted(PROFILES_DIR.glob("*.json")):
        data = load_json_file(p, None)
        if isinstance(data, dict) and data.get("name"):
            data.setdefault("type","keyboard"); data.setdefault("keys", DEFAULT_PROFILE["keys"].copy())
            profiles[p.stem] = data
    if not profiles: profiles["padrao"] = json.loads(json.dumps(DEFAULT_PROFILE))
    return profiles

def pretty_size(n):
    try: n=float(n)
    except Exception: return ""
    for unit in ("B","KB","MB","GB"):
        if n < 1024 or unit=="GB": return f"{int(n)} {unit}" if unit=="B" else f"{n:.1f} {unit}"
        n/=1024
    return f"{n:.1f} GB"

def safe_join(base: Path, rel: str):
    target = (base / rel).resolve()
    try: target.relative_to(base.resolve())
    except Exception: return None
    return target

def sanitize_name(name: str) -> str:
    name = re.sub(r"[^\w\-. ()\[\]]+","_", name, flags=re.UNICODE).strip()
    return name[:120] if name else "game"

def cover_path_for(game: dict) -> Path:
    core = game.get("core","rom")
    base = sanitize_name(game.get("name") or Path(game.get("path","game")).stem)
    hid = hashlib.md5((game.get("path","")+"|"+core).encode("utf-8","ignore")).hexdigest()[:8]
    return COVERS_DIR / core / f"{base}_{hid}.png"

def libretro_thumb_url(core: str, game_name: str):
    system = CORE_TO_THUMB_SYSTEM.get(core)
    if not system: return None
    name = game_name
    for k,v in {"&":"_","*":"_","/":"_",":":"_","`":"_","<":"_",">":"_","?":"_","\\":"_","|":"_",'"':"_"}.items(): name=name.replace(k,v)
    return "https://thumbnails.libretro.com/" + urllib.parse.quote(system) + "/Named_Boxarts/" + urllib.parse.quote(name + ".png")

# ---------- server ----------
class ArcadeHandler(BaseHTTPRequestHandler):
    server_version = "RitmadaArcade/1.0"
    def log_message(self, fmt, *args): return
    def _send_headers(self, code, content_type="application/octet-stream", content_length=None, extra=None):
        self.send_response(code); self.send_header("Content-Type", content_type)
        if content_length is not None: self.send_header("Content-Length", str(content_length))
        self.send_header("Cache-Control","no-cache"); self.send_header("Access-Control-Allow-Origin","*")
        for k,v in (extra or {}).items(): self.send_header(k,v)
        self.end_headers()
    def _send_bytes(self, code, body=b"", content_type="application/octet-stream", extra=None):
        self._send_headers(code, content_type, len(body), extra)
        if body: self.wfile.write(body)
    def _serve_file(self, path: Path, download_name=None):
        if not path.exists() or not path.is_file(): self._send_bytes(404,b"not found","text/plain; charset=utf-8"); return
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if path.suffix==".js": ctype="text/javascript; charset=utf-8"
        elif path.suffix==".css": ctype="text/css; charset=utf-8"
        elif path.suffix==".html": ctype="text/html; charset=utf-8"
        elif path.suffix==".wasm": ctype="application/wasm"
        size = path.stat().st_size
        extra = {"Content-Disposition": f"inline; filename*=UTF-8''{urllib.parse.quote(download_name or path.name)}","Accept-Ranges":"bytes"}
        rh = self.headers.get("Range")
        if rh and rh.startswith("bytes="):
            try:
                spec=rh.replace("bytes=","",1); s,e=spec.split("-",1)
                start=int(s) if s else 0; end=int(e) if e else size-1; end=min(end,size-1); length=end-start+1
                self.send_response(206); self.send_header("Content-Type",ctype); self.send_header("Content-Length",str(length))
                self.send_header("Content-Range",f"bytes {start}-{end}/{size}"); self.send_header("Accept-Ranges","bytes")
                self.send_header("Cache-Control","no-cache"); self.send_header("Access-Control-Allow-Origin","*"); self.send_header("Content-Disposition",extra["Content-Disposition"]); self.end_headers()
                with open(path,"rb") as f:
                    f.seek(start); rem=length
                    while rem>0:
                        chunk=f.read(min(1024*256,rem))
                        if not chunk: break
                        self.wfile.write(chunk); rem-=len(chunk)
                return
            except Exception: pass
        self._send_headers(200, ctype, size, extra)
        with open(path,"rb") as f:
            while True:
                chunk=f.read(1024*256)
                if not chunk: break
                self.wfile.write(chunk)
    def do_GET(self):
        parsed=urllib.parse.urlparse(self.path); path=parsed.path; qs=urllib.parse.parse_qs(parsed.query)
        if path in ("/","/app","/app/"): path="/app/player.html"
        if path=="/rom":
            p=Path(qs.get("path",[""])[0])
            if not str(p): self._send_bytes(400,b"missing path","text/plain; charset=utf-8"); return
            if not p.exists() or not p.is_file(): self._send_bytes(404,b"not found","text/plain; charset=utf-8"); return
            self._serve_file(p); return
        if path.startswith("/bios/"):
            t=safe_join(BIOS_DIR, urllib.parse.unquote(path[len("/bios/"):]))
            if not t: self._send_bytes(403,b"forbidden","text/plain; charset=utf-8"); return
            self._serve_file(t); return
        if path.startswith("/covers/"):
            t=safe_join(COVERS_DIR, urllib.parse.unquote(path[len("/covers/"):]))
            if not t: self._send_bytes(403,b"forbidden","text/plain; charset=utf-8"); return
            self._serve_file(t); return
        if path=="/profile":
            name=qs.get("name",["padrao"])[0]; prof=load_profiles().get(name, DEFAULT_PROFILE)
            self._send_bytes(200, json.dumps(prof,ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8"); return
        rel=path.lstrip("/"); t=safe_join(BUNDLE_DIR, rel)
        if not t or not t.exists() or not t.is_file(): t=safe_join(BASE_DIR, rel)
        if not t: self._send_bytes(403,b"forbidden","text/plain; charset=utf-8"); return
        self._serve_file(t)

class LocalServer:
    def __init__(self, host="127.0.0.1", port=0):
        self.httpd = ThreadingHTTPServer((host,port), ArcadeHandler)
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
    def start(self): self.thread.start()
    def stop(self):
        try: self.httpd.shutdown()
        except Exception: pass
    @property
    def base_url(self): return f"http://127.0.0.1:{self.port}"

# ---------- cover worker ----------
class CoverWorker(QObject):
    finished = Signal(str,str)
    def __init__(self, game: dict): super().__init__(); self.game=dict(game)
    def run(self):
        gid=self.game.get("id","")
        try:
            dest=cover_path_for(self.game)
            if dest.exists() and dest.stat().st_size>1024: self.finished.emit(gid,str(dest)); return
            dest.parent.mkdir(parents=True, exist_ok=True)
            url=libretro_thumb_url(self.game.get("core",""), self.game.get("name",""))
            if url:
                try:
                    req=urllib.request.Request(url, headers={"User-Agent":"RitmadaArcade/1.0"})
                    with urllib.request.urlopen(req, timeout=10) as resp: data=resp.read()
                    if data and len(data)>1024: dest.write_bytes(data); self.finished.emit(gid,str(dest)); return
                except Exception: pass
            self._make_placeholder(dest)
            self.finished.emit(gid, str(dest) if dest.exists() else "")
        except Exception: self.finished.emit(gid,"")
    def _make_placeholder(self, dest: Path):
        try:
            from PIL import Image, ImageDraw, ImageFont
            w,h=600,800; core=self.game.get("core","ROM"); name=self.game.get("name","Jogo")
            palettes=[("#142a22","#7ef0c0"),("#1a1530","#c79bff"),("#2a1f14","#ffcc66"),("#142233","#7fd7ff"),("#2a141a","#ff8ea0"),("#1f2a14","#b8e07a")]
            bg,accent=palettes[sum(ord(c) for c in core)%len(palettes)]
            img=Image.new("RGB",(w,h),bg); d=ImageDraw.Draw(img)
            d.rectangle([24,24,w-25,h-25],outline=accent,width=3); d.rectangle([36,36,w-37,h-37],outline="#556677",width=1)
            d.rectangle([60,70,w-60,220],fill=accent)
            core_label=CORE_LABELS.get(core,core).upper()
            try:
                font_mid=ImageFont.truetype("arial.ttf",34); font_small=ImageFont.truetype("arial.ttf",24); font_core=ImageFont.truetype("arialbd.ttf",40)
            except Exception:
                font_mid=font_small=font_core=ImageFont.load_default()
            bbox=d.textbbox((0,0),core_label,font=font_core); tw=bbox[2]-bbox[0]; d.text(((w-tw)/2,125),core_label,fill=bg,font=font_core)
            words=name.replace("_"," ").replace("-"," ").split(); lines=[]; line=""
            for word in words:
                test=(line+" "+word).strip(); bbox=d.textbbox((0,0),test,font=font_mid)
                if bbox[2]-bbox[0] > w-140 and line: lines.append(line); line=word
                else: line=test
            if line: lines.append(line)
            y=320
            for ln in lines[:6]:
                bbox=d.textbbox((0,0),ln,font=font_mid); tw=bbox[2]-bbox[0]; d.text(((w-tw)/2,y),ln,fill="#f2f6fb",font=font_mid); y+=50
            footer="RITMADA ARCADE"; bbox=d.textbbox((0,0),footer,font=font_small); tw=bbox[2]-bbox[0]; d.text(((w-tw)/2,h-100),footer,fill=accent,font=font_small)
            d.line([100,280,w-100,280],fill=accent,width=2); d.line([140,h-140,w-140,h-140],fill=accent,width=1)
            dest.parent.mkdir(parents=True, exist_ok=True); img.save(dest,"PNG")
        except Exception: pass

# ---------- dialogs ----------
class KeyCaptureDialog(QDialog):
    def __init__(self, parent, button_name, current):
        super().__init__(parent)
        self.setWindowTitle(f"Mapear: {button_name}"); self.setFixedSize(360,150); self.captured=None
        lay=QVBoxLayout(self)
        t=QLabel(f"Pressione a tecla para: {button_name}"); t.setAlignment(Qt.AlignCenter); t.setStyleSheet("font-size:14px;font-weight:600;"); lay.addWidget(t)
        self.info=QLabel(f"Atual: {current}"); self.info.setAlignment(Qt.AlignCenter); lay.addWidget(self.info)
        btns=QDialogButtonBox(QDialogButtonBox.Cancel); btns.rejected.connect(self.reject); lay.addWidget(btns)
    def keyPressEvent(self, event):
        if event.key()==Qt.Key_Escape: self.reject(); return
        k=event.key(); txt=event.text()
        m={Qt.Key_Up:"ArrowUp",Qt.Key_Down:"ArrowDown",Qt.Key_Left:"ArrowLeft",Qt.Key_Right:"ArrowRight",Qt.Key_Return:"Enter",Qt.Key_Enter:"NumpadEnter",Qt.Key_Shift:"ShiftLeft",Qt.Key_Control:"ControlLeft",Qt.Key_Alt:"AltLeft",Qt.Key_Space:"Space",Qt.Key_Tab:"Tab",Qt.Key_Backspace:"Backspace"}
        if Qt.Key_A<=k<=Qt.Key_Z: code="Key"+chr(k)
        elif Qt.Key_0<=k<=Qt.Key_9: code="Digit"+chr(k)
        elif Qt.Key_F1<=k<=Qt.Key_F12: code="F"+str(k-Qt.Key_F1+1)
        elif k in m: code=m[k]
        else:
            p={",":"Comma",".":"Period","/":"Slash",";":"Semicolon","'":"Quote","[":"BracketLeft","]":"BracketRight","\\":"Backslash","-":"Minus","=":"Equal","`":"Backquote"}
            code=p.get(txt, QKeySequence(k).toString() or f"Key{k}")
        self.captured=code; self.info.setText(f"Capturado: {code}"); QTimer.singleShot(120, self.accept)

class ProfileEditorDialog(QDialog):
    def __init__(self, parent, key, profile):
        super().__init__(parent); self.setWindowTitle(f"Editar perfil: {profile.get('name',key)}"); self.setMinimumSize(520,560)
        self.profile=json.loads(json.dumps(profile)); lay=QVBoxLayout(self); form=QFormLayout()
        self.name_edit=QLineEdit(self.profile.get("name","")); form.addRow("Nome:", self.name_edit)
        self.type_combo=QComboBox(); self.type_combo.addItem("Teclado","keyboard"); self.type_combo.addItem("Gamepad","gamepad")
        i=self.type_combo.findData(self.profile.get("type","keyboard")); 
        if i>=0: self.type_combo.setCurrentIndex(i)
        form.addRow("Tipo:", self.type_combo); lay.addLayout(form)
        lay.addWidget(QLabel("Mapeamento (clique em 'Mapear' e pressione a tecla):"))
        scroll=QWidget(); grid=QFormLayout(scroll); grid.setSpacing(6); self.map_rows={}
        for k,label in BUTTON_LABELS:
            row=QHBoxLayout(); val=QLabel(self.profile.get("keys",{}).get(k,"")); val.setMinimumWidth(140)
            val.setStyleSheet("background:#111a28;border:1px solid #2a3650;border-radius:6px;padding:6px;")
            btn=QPushButton("Mapear"); btn.clicked.connect(lambda _,kk=k,lab=label: self.capture(kk,lab))
            row.addWidget(val,1); row.addWidget(btn); grid.addRow(label+":", row); self.map_rows[k]=val
        sa=QScrollArea(); sa.setWidgetResizable(True); sa.setWidget(scroll); lay.addWidget(sa,1)
        btns=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel); btns.accepted.connect(self.save); btns.rejected.connect(self.reject); lay.addWidget(btns)
    def capture(self,key,label):
        dlg=KeyCaptureDialog(self,label,self.profile.get("keys",{}).get(key,""))
        if dlg.exec()==QDialog.Accepted and dlg.captured:
            self.profile.setdefault("keys",{})[key]=dlg.captured; self.map_rows[key].setText(dlg.captured)
    def save(self):
        self.profile["name"]=self.name_edit.text().strip() or self.profile.get("name","Perfil")
        self.profile["type"]=self.type_combo.currentData(); self.accept()

class SettingsDialog(QDialog):
    def __init__(self, parent, cfg, profiles):
        super().__init__(parent); self.setWindowTitle("Configurações"); self.setMinimumSize(620,560)
        self.cfg=cfg.copy(); self.profiles=profiles; layout=QVBoxLayout(self); tabs=QTabWidget(); layout.addWidget(tabs)
        general=QWidget(); form=QFormLayout(general); form.setSpacing(10)
        self.theme_combo=QComboBox(); [self.theme_combo.addItem(v["name"],k) for k,v in THEMES.items()]
        i=self.theme_combo.findData(cfg.get("theme","arcade_green")); 
        if i>=0: self.theme_combo.setCurrentIndex(i)
        form.addRow("Tema:", self.theme_combo)
        self.profile_combo=QComboBox()
        for k,v in profiles.items(): self.profile_combo.addItem(f"{v.get('name',k)} ({v.get('type','keyboard')})", k)
        i=self.profile_combo.findData(cfg.get("active_profile","padrao")); 
        if i>=0: self.profile_combo.setCurrentIndex(i)
        form.addRow("Perfil de controle:", self.profile_combo)
        self.shader_combo=QComboBox(); [self.shader_combo.addItem(l,v) for l,v in [("Nenhum",""),("CRT","crt"),("LCD","lcd")]]
        i=self.shader_combo.findData(cfg.get("shader","")); 
        if i>=0: self.shader_combo.setCurrentIndex(i)
        form.addRow("Filtro visual:", self.shader_combo)
        self.aspect_combo=QComboBox(); [self.aspect_combo.addItem(l,v) for l,v in [("Nativo do core","core"),("4:3","4:3"),("16:9","16:9"),("Esticar","stretch")]]
        i=self.aspect_combo.findData(cfg.get("aspect_ratio","core")); 
        if i>=0: self.aspect_combo.setCurrentIndex(i)
        form.addRow("Proporção:", self.aspect_combo)
        vol_row=QHBoxLayout(); self.volume_slider=QSlider(Qt.Horizontal); self.volume_slider.setRange(0,100); self.volume_slider.setValue(int(float(cfg.get("volume",0.8))*100))
        self.vol_label=QLabel(f"{self.volume_slider.value()}%"); self.volume_slider.valueChanged.connect(lambda v:self.vol_label.setText(f"{v}%"))
        vol_row.addWidget(self.volume_slider,1); vol_row.addWidget(self.vol_label); form.addRow("Volume:", vol_row)
        self.scanlines_check=QCheckBox("Scanlines no player"); self.scanlines_check.setChecked(bool(cfg.get("scanlines",True)))
        self.autocover_check=QCheckBox("Baixar/gerar capa automaticamente ao importar"); self.autocover_check.setChecked(bool(cfg.get("auto_cover",True)))
        self.mute_check=QCheckBox("Iniciar sem som"); self.mute_check.setChecked(bool(cfg.get("mute",False)))
        form.addRow("",self.scanlines_check); form.addRow("",self.autocover_check); form.addRow("",self.mute_check)
        tabs.addTab(general,"Geral")
        prof_tab=QWidget(); v=QVBoxLayout(prof_tab); v.addWidget(QLabel("Perfis de controle (teclado/gamepad):"))
        self.profile_list=QListWidget(); v.addWidget(self.profile_list,1); self._refresh_profiles()
        pbtns=QHBoxLayout()
        for text,fn in [("Novo",self.create_profile),("Editar mapeamento",self.edit_profile),("Duplicar",self.dup_profile),("Excluir",self.delete_profile)]:
            b=QPushButton(text); b.clicked.connect(fn); pbtns.addWidget(b)
        v.addLayout(pbtns)
        hint=QLabel("Dica: gamepad usa o mapeamento padrão do navegador. Você também pode remapear pelo menu interno do EmulatorJS durante o jogo.")
        hint.setWordWrap(True); hint.setObjectName("muted"); v.addWidget(hint); tabs.addTab(prof_tab,"Controles")
        about=QWidget(); av=QVBoxLayout(about)
        about_lbl=QLabel(f"<h2>{APP_NAME}</h2><p>Front-end desktop profissional para emulação (EmulatorJS + PySide6).</p>"
            f"<p><b>ROMs:</b> {ROMS_DIR}<br><b>BIOS:</b> {BIOS_DIR}<br><b>Capas:</b> {COVERS_DIR}<br><b>Perfis:</b> {PROFILES_DIR}</p>"
            "<p>Primeiro uso de um core precisa de internet para baixar o core. PS1/PSP/NDS podem exigir BIOS na pasta bios/.</p>")
        about_lbl.setWordWrap(True); about_lbl.setTextFormat(Qt.RichText); av.addWidget(about_lbl); av.addStretch(1); tabs.addTab(about,"Sobre")
        btns=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel); btns.accepted.connect(self.accept); btns.rejected.connect(self.reject); layout.addWidget(btns)
    def _refresh_profiles(self):
        self.profile_list.clear(); self.profiles=load_profiles()
        for k,v in self.profiles.items():
            it=QListWidgetItem(f"{v.get('name',k)}  [{v.get('type','keyboard')}]  —  {k}.json"); it.setData(Qt.UserRole,k); self.profile_list.addItem(it)
        cur=self.profile_combo.currentData(); self.profile_combo.clear()
        for k,v in self.profiles.items(): self.profile_combo.addItem(f"{v.get('name',k)} ({v.get('type','keyboard')})", k)
        i=self.profile_combo.findData(cur); 
        if i>=0: self.profile_combo.setCurrentIndex(i)
    def _sel_key(self):
        it=self.profile_list.currentItem(); return it.data(Qt.UserRole) if it else None
    def create_profile(self):
        name,ok=QInputDialog.getText(self,"Novo perfil","Nome do perfil:")
        if not ok or not name.strip(): return
        key=sanitize_name(name.strip().lower().replace(' ','_')); prof=json.loads(json.dumps(DEFAULT_PROFILE)); prof["name"]=name.strip()
        save_json_file(PROFILES_DIR/f"{key}.json", prof); self._refresh_profiles()
    def dup_profile(self):
        k=self._sel_key(); 
        if not k: return
        prof=self.profiles.get(k, DEFAULT_PROFILE); name,ok=QInputDialog.getText(self,"Duplicar perfil","Nome do novo perfil:", text=prof.get("name","Perfil")+" copia")
        if not ok or not name.strip(): return
        nk=sanitize_name(name.strip().lower().replace(' ','_')); np=json.loads(json.dumps(prof)); np["name"]=name.strip(); save_json_file(PROFILES_DIR/f"{nk}.json", np); self._refresh_profiles()
    def edit_profile(self):
        k=self._sel_key(); 
        if not k: return
        prof=self.profiles.get(k); 
        if not prof: return
        dlg=ProfileEditorDialog(self,k,prof)
        if dlg.exec()==QDialog.Accepted: save_json_file(PROFILES_DIR/f"{k}.json", dlg.profile); self._refresh_profiles()
    def delete_profile(self):
        k=self._sel_key(); 
        if not k: return
        if k in ("padrao","arcade_wasd","gamepad"): QMessageBox.warning(self,"Perfis","Esse perfil padrão não pode ser excluído."); return
        if QMessageBox.question(self,"Excluir",f"Excluir '{k}'?")==QMessageBox.Yes:
            p=PROFILES_DIR/f"{k}.json"; 
            if p.exists(): p.unlink()
            self._refresh_profiles()
    def get_config(self):
        cfg=self.cfg.copy(); cfg["theme"]=self.theme_combo.currentData(); cfg["active_profile"]=self.profile_combo.currentData()
        cfg["shader"]=self.shader_combo.currentData(); cfg["aspect_ratio"]=self.aspect_combo.currentData(); cfg["volume"]=round(self.volume_slider.value()/100.0,2)
        cfg["scanlines"]=self.scanlines_check.isChecked(); cfg["auto_cover"]=self.autocover_check.isChecked(); cfg["mute"]=self.mute_check.isChecked(); return cfg

# ---------- main window ----------
class MainWindow(QMainWindow):
    def __init__(self, server: LocalServer):
        super().__init__()
        self.server = server
        self.cfg = load_config()
        self.profiles = load_profiles()
        self.library = load_library()
        self.current_game = None
        self.filtered = []
        self.cover_threads = []

        self.setWindowTitle(APP_NAME + " — Clássicos")
        self.resize(1520, 900)
        self.setMinimumSize(1180, 720)
        self.setAcceptDrops(True)
        self._build_ui()
        self.apply_theme(self.cfg.get("theme","arcade_green"))
        self.refresh_library()
        self.statusBar().showMessage("Pronto. Importe uma ROM ou selecione um jogo da biblioteca.")

    def _build_ui(self):
        root = QWidget(); self.setCentralWidget(root)
        outer = QHBoxLayout(root); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)

        # Sidebar
        sidebar = QFrame(); sidebar.setObjectName("sidebar"); sidebar.setFixedWidth(340)
        side = QVBoxLayout(sidebar); side.setContentsMargins(18,20,18,18); side.setSpacing(12)

        brand = QHBoxLayout(); brand.setSpacing(12)
        mark = QLabel("RA"); mark.setObjectName("brandMark"); mark.setFixedSize(46,46); mark.setAlignment(Qt.AlignCenter)
        bb = QVBoxLayout(); bb.setSpacing(2)
        name = QLabel("Ritmada Arcade"); name.setObjectName("brandName")
        sub = QLabel("desktop edition • pro"); sub.setObjectName("brandSub")
        bb.addWidget(name); bb.addWidget(sub); brand.addWidget(mark); brand.addLayout(bb); brand.addStretch(1)
        side.addLayout(brand)

        line = QFrame(); line.setFrameShape(QFrame.HLine); line.setObjectName("line"); side.addWidget(line)

        side.addWidget(self._section("SISTEMA (AO IMPORTAR)"))
        self.system_combo = QComboBox()
        for k,v in SYSTEMS.items(): self.system_combo.addItem(v,k)
        side.addWidget(self.system_combo)

        btn_row = QHBoxLayout(); btn_row.setSpacing(8)
        self.import_btn = QPushButton("Importar ROM"); self.import_btn.setObjectName("primaryBtn"); self.import_btn.clicked.connect(self.import_rom)
        self.import_folder_btn = QPushButton("Pasta"); self.import_folder_btn.setObjectName("ghostBtn"); self.import_folder_btn.clicked.connect(self.import_folder)
        btn_row.addWidget(self.import_btn,1); btn_row.addWidget(self.import_folder_btn); side.addLayout(btn_row)

        side.addWidget(self._section("BIBLIOTECA"))
        self.search = QLineEdit(); self.search.setPlaceholderText("Buscar jogo..."); self.search.textChanged.connect(self.refresh_library); side.addWidget(self.search)

        fr = QHBoxLayout(); fr.setSpacing(8)
        self.filter_combo = QComboBox(); self.filter_combo.addItem("Todos os sistemas","all")
        for k,v in SYSTEMS.items():
            if k=="auto": continue
            self.filter_combo.addItem(v,k)
        self.filter_combo.currentIndexChanged.connect(self.refresh_library); fr.addWidget(self.filter_combo,1)
        self.fav_only_btn = QPushButton("★"); self.fav_only_btn.setCheckable(True); self.fav_only_btn.setObjectName("ghostBtn")
        self.fav_only_btn.setToolTip("Somente favoritos"); self.fav_only_btn.clicked.connect(self.refresh_library); fr.addWidget(self.fav_only_btn)
        side.addLayout(fr)

        self.list_widget = QListWidget(); self.list_widget.setObjectName("gameList")
        self.list_widget.setSelectionMode(QAbstractItemView.SingleSelection)
        self.list_widget.itemDoubleClicked.connect(self.launch_selected)
        self.list_widget.currentItemChanged.connect(self.on_selection_changed)
        self.list_widget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list_widget.customContextMenuRequested.connect(self.show_item_menu)
        self.list_widget.setSpacing(4)
        side.addWidget(self.list_widget,1)

        # cover preview
        self.cover_label = QLabel(); self.cover_label.setObjectName("coverPreview")
        self.cover_label.setFixedHeight(240); self.cover_label.setAlignment(Qt.AlignCenter)
        self.cover_label.setText("Sem capa")
        self.cover_label.setStyleSheet("background:#0d1420;border:1px solid #22304a;border-radius:10px;color:#6f8098;")
        side.addWidget(self.cover_label)

        bottom = QHBoxLayout(); bottom.setSpacing(8)
        self.open_roms_btn = QPushButton("Pasta ROMs"); self.open_roms_btn.setObjectName("ghostBtn"); self.open_roms_btn.clicked.connect(lambda: self.open_in_explorer(ROMS_DIR))
        self.open_bios_btn = QPushButton("BIOS"); self.open_bios_btn.setObjectName("ghostBtn"); self.open_bios_btn.clicked.connect(lambda: self.open_in_explorer(BIOS_DIR))
        self.settings_btn = QPushButton("Config"); self.settings_btn.setObjectName("ghostBtn"); self.settings_btn.clicked.connect(self.open_settings)
        bottom.addWidget(self.open_roms_btn,1); bottom.addWidget(self.open_bios_btn); bottom.addWidget(self.settings_btn)
        side.addLayout(bottom)

        self.count_label = QLabel("0 jogos"); self.count_label.setObjectName("muted"); side.addWidget(self.count_label)
        outer.addWidget(sidebar)

        # Main
        main = QFrame(); main.setObjectName("main"); ml = QVBoxLayout(main); ml.setContentsMargins(22,20,22,18); ml.setSpacing(14)
        top = QHBoxLayout(); top.setSpacing(10)
        tb = QVBoxLayout(); tb.setSpacing(4)
        eyebrow = QLabel("CONSOLE"); eyebrow.setObjectName("eyebrow")
        self.game_title = QLabel("Selecione um jogo"); self.game_title.setObjectName("gameTitle")
        self.game_meta = QLabel("Importe uma ROM para começar."); self.game_meta.setObjectName("gameMeta")
        tb.addWidget(eyebrow); tb.addWidget(self.game_title); tb.addWidget(self.game_meta)
        top.addLayout(tb,1)

        self.fav_btn = QPushButton("☆ Favoritar"); self.fav_btn.setObjectName("ghostBtn"); self.fav_btn.clicked.connect(self.toggle_favorite_current); self.fav_btn.setEnabled(False)
        self.reload_btn = QPushButton("Recarregar"); self.reload_btn.setObjectName("ghostBtn"); self.reload_btn.clicked.connect(self.reload_current); self.reload_btn.setEnabled(False)
        self.full_btn = QPushButton("Tela cheia"); self.full_btn.setObjectName("ghostBtn"); self.full_btn.clicked.connect(self.toggle_fullscreen)
        self.launch_btn = QPushButton("Jogar"); self.launch_btn.setObjectName("primaryBtn"); self.launch_btn.clicked.connect(self.launch_selected)
        for b in (self.fav_btn,self.reload_btn,self.full_btn,self.launch_btn): top.addWidget(b)
        ml.addLayout(top)

        self.web = QWebEngineView(); self.web.setObjectName("webview"); self.web.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.web.setContextMenuPolicy(Qt.NoContextMenu)
        s = self.web.settings()
        s.setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, True)
        s.setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, True)
        s.setAttribute(QWebEngineSettings.PlaybackRequiresUserGesture, False)
        s.setAttribute(QWebEngineSettings.FullScreenSupportEnabled, True)
        s.setAttribute(QWebEngineSettings.FocusOnNavigationEnabled, True)
        self.web.page().fullScreenRequested.connect(self._handle_fullscreen_request)
        ml.addWidget(self.web,1)

        info = QFrame(); info.setObjectName("infoBar"); il = QHBoxLayout(info); il.setContentsMargins(14,10,14,10); il.setSpacing(18)
        self.status_label = QLabel("Status: pronto"); self.status_label.setObjectName("infoText")
        self.hint_label = QLabel("Dica: arraste ROMs para importar. F11 tela cheia. Ctrl+O importar. Ctrl+, configurações."); self.hint_label.setObjectName("infoTextMuted")
        il.addWidget(self.status_label); il.addWidget(self.hint_label,1)
        ml.addWidget(info)
        outer.addWidget(main,1)

        self.setStatusBar(QStatusBar())
        QShortcut(QKeySequence("F11"), self, activated=self.toggle_fullscreen)
        QShortcut(QKeySequence("Ctrl+O"), self, activated=self.import_rom)
        QShortcut(QKeySequence("Ctrl+F"), self, activated=self.search.setFocus)
        QShortcut(QKeySequence("Ctrl+,"), self, activated=self.open_settings)
        QShortcut(QKeySequence("Return"), self.list_widget, activated=self.launch_selected)

        self.web.setUrl(QUrl(self.server.base_url + "/app/player.html"))

    def _section(self, text):
        l = QLabel(text); l.setObjectName("sectionLabel"); return l

    def apply_theme(self, theme_key):
        t = THEMES.get(theme_key, THEMES["arcade_green"])
        accent=t["accent"]; accent2=t["accent2"]; bg=t["bg"]; sidebar=t["sidebar"]; surface=t["surface"]; line=t["line"]; text=t["text"]; muted=t["muted"]
        self.setStyleSheet(f"""
            QMainWindow, QWidget {{ background: {bg}; color: {text}; font-family: 'Segoe UI'; font-size: 13px; }}
            #sidebar {{ background: {sidebar}; border-right: 1px solid {line}; }}
            #main {{ background: {bg}; }}
            #brandMark {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 {accent}, stop:1 {accent2}); color: #0b1a14; font-weight: 700; font-size: 15px; border-radius: 12px; }}
            #brandName {{ font-size: 20px; font-weight: 700; color: {text}; }}
            #brandSub {{ font-size: 11px; color: {muted}; }}
            #sectionLabel {{ font-size: 10px; font-weight: 700; color: {muted}; letter-spacing: 1px; margin-top: 4px; }}
            #line {{ color: {line}; background: {line}; max-height: 1px; border: none; }}
            QLineEdit, QComboBox {{ background: {surface}; border: 1px solid {line}; border-radius: 9px; padding: 9px 12px; color: {text}; selection-background-color: {accent2}; }}
            QLineEdit:focus, QComboBox:focus {{ border: 1px solid {accent}; }}
            QComboBox::drop-down {{ border: none; width: 24px; }}
            QComboBox QAbstractItemView {{ background: {surface}; color: {text}; border: 1px solid {line}; selection-background-color: {accent2}; }}
            QPushButton {{ background: {surface}; color: {text}; border: 1px solid {line}; border-radius: 9px; padding: 10px 14px; font-weight: 600; }}
            QPushButton:hover {{ border-color: {accent}; }}
            QPushButton#primaryBtn {{ background: {accent}; color: #0b1a14; border: 1px solid {accent}; }}
            QPushButton#primaryBtn:hover {{ background: {accent2}; }}
            QPushButton#ghostBtn {{ background: {surface}; }}
            QPushButton#ghostBtn:checked {{ border: 1px solid {accent}; color: {accent}; }}
            QListWidget#gameList {{ background: {bg}; border: 1px solid {line}; border-radius: 12px; padding: 6px; outline: 0; }}
            QListWidget#gameList::item {{ background: {surface}; border: 1px solid transparent; border-radius: 8px; padding: 10px 10px; margin: 2px 0px; color: {text}; }}
            QListWidget#gameList::item:hover {{ border: 1px solid {line}; }}
            QListWidget#gameList::item:selected {{ background: {sidebar}; border: 1px solid {accent}; color: {text}; }}
            #eyebrow {{ color: {accent}; font-size: 10px; font-weight: 700; letter-spacing: 1.5px; }}
            #gameTitle {{ font-size: 28px; font-weight: 700; color: {text}; }}
            #gameMeta {{ font-size: 12px; color: {muted}; }}
            #infoBar {{ background: {sidebar}; border: 1px solid {line}; border-radius: 12px; }}
            #infoText {{ color: {text}; font-size: 12px; }}
            #infoTextMuted {{ color: {muted}; font-size: 12px; }}
            #muted {{ color: {muted}; font-size: 11px; }}
            QStatusBar {{ background: {sidebar}; color: {muted}; border-top: 1px solid {line}; }}
            QMenu {{ background: {surface}; color: {text}; border: 1px solid {line}; }}
            QMenu::item {{ padding: 8px 18px; }}
            QMenu::item:selected {{ background: {accent2}; color: #0b1a14; }}
            QScrollBar:vertical {{ background: transparent; width: 10px; margin: 4px; }}
            QScrollBar::handle:vertical {{ background: {line}; min-height: 30px; border-radius: 5px; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
            QDialog {{ background: {bg}; color: {text}; }}
        """)
        # update cover border
        self.cover_label.setStyleSheet(f"background:{sidebar};border:1px solid {line};border-radius:10px;color:{muted};")

    # ---------- library ----------
    def refresh_library(self):
        q=(self.search.text() or "").strip().lower()
        sys_filter=self.filter_combo.currentData()
        fav_only=self.fav_only_btn.isChecked()
        items=list(self.library)
        items.sort(key=lambda g: ((0 if g.get("favorite") else 1), -(self._ts(g.get("lastPlayed"))), (g.get("name") or "").lower()))
        self.filtered=[]; self.list_widget.clear()
        for g in items:
            if sys_filter and sys_filter!="all" and g.get("core")!=sys_filter: continue
            if fav_only and not g.get("favorite"): continue
            hay=f"{g.get('name','')} {g.get('core','')} {g.get('path','')}".lower()
            if q and q not in hay: continue
            self.filtered.append(g)
            label_core=CORE_LABELS.get(g.get("core"), g.get("core","ROM"))
            star="★ " if g.get("favorite") else ""
            size=pretty_size(g.get("size",0))
            meta=f"{label_core}"+(f" · {size}" if size else "")
            item=QListWidgetItem(f"{star}{g.get('name','(sem nome)')}\n{meta}")
            item.setData(Qt.UserRole, g.get("id")); item.setToolTip(g.get("path","")); item.setSizeHint(QSize(0,56))
            self.list_widget.addItem(item)
        total=len(self.library); shown=len(self.filtered)
        self.count_label.setText(f"{shown} / {total} jogos" if (q or sys_filter!="all" or fav_only) else f"{total} jogos")

    def _ts(self, s):
        if not s: return 0
        try: return datetime.fromisoformat(s).timestamp()
        except Exception: return 0

    def _find_game(self, game_id):
        for g in self.library:
            if g.get("id")==game_id: return g
        return None

    def _selected_game(self):
        item=self.list_widget.currentItem()
        if not item: return None
        return self._find_game(item.data(Qt.UserRole))

    def upsert_game(self, path, core=None):
        path=str(Path(path)); p=Path(path)
        if not p.exists() or not p.is_file():
            QMessageBox.warning(self,"Arquivo não encontrado",f"Não encontrei:\n{path}"); return None
        core=detect_core(path, core or "auto") or "nes"
        for g in self.library:
            if os.path.normcase(g.get("path",""))==os.path.normcase(path):
                g["core"]=core; g["name"]=p.stem
                try: g["size"]=p.stat().st_size
                except Exception: pass
                save_library(self.library); self.refresh_library(); return g
        game={"id":hashlib.md5(os.path.normcase(path).encode('utf-8','ignore')).hexdigest()[:12],"name":p.stem,"path":path,"core":core,"size":p.stat().st_size if p.exists() else 0,"favorite":False,"plays":0,"lastPlayed":None,"addedAt":datetime.now().isoformat(timespec="seconds"),"cover":""}
        self.library.append(game); save_library(self.library); self.refresh_library()
        if self.cfg.get("auto_cover", True): self.fetch_cover_async(game)
        return game

    # ---------- covers ----------
    def fetch_cover_async(self, game):
        # skip if exists
        existing = game.get("cover")
        if existing and Path(existing).exists():
            return
        worker = CoverWorker(game)
        thread = QThread(self)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.finished.connect(self.on_cover_ready)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        self.cover_threads.append(thread)
        thread.start()

    def on_cover_ready(self, game_id, cover_path):
        g=self._find_game(game_id)
        if not g: return
        if cover_path:
            g["cover"]=cover_path; save_library(self.library)
            if self.current_game and self.current_game.get("id")==game_id:
                self.show_cover(g)
            # update preview if selected
            sel=self._selected_game()
            if sel and sel.get("id")==game_id: self.show_cover(g)

    def show_cover(self, game):
        cover = game.get("cover") if game else None
        if cover and Path(cover).exists():
            pm = QPixmap(cover)
            if not pm.isNull():
                self.cover_label.setPixmap(pm.scaled(self.cover_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
                return
        self.cover_label.setPixmap(QPixmap())
        self.cover_label.setText("Sem capa")

    def on_selection_changed(self, current, previous):
        g=self._selected_game()
        self.show_cover(g)

    # ---------- actions ----------
    def import_rom(self):
        path,_ = QFileDialog.getOpenFileName(self, "Selecionar ROM", str(ROMS_DIR), ROM_FILTER)
        if not path: return
        game=self.upsert_game(path, self.system_combo.currentData())
        if game: self.launch_game(game)

    def import_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Selecionar pasta com ROMs", str(ROMS_DIR))
        if not folder: return
        core=self.system_combo.currentData(); added=0; last=None
        for p in sorted(Path(folder).rglob("*")):
            if p.is_file() and p.suffix.lower() in EXT_TO_CORE:
                g=self.upsert_game(str(p), core)
                if g: added+=1; last=g
        self.statusBar().showMessage(f"{added} ROM(s) importadas da pasta.")
        self.refresh_library()

    def launch_selected(self):
        game=self._selected_game()
        if not game:
            if self.current_game: self.launch_game(self.current_game)
            return
        self.launch_game(game)

    def _find_pcsx2(self):
        cfg_path = (self.cfg.get("pcsx2_path") or "").strip()
        candidates = []
        if cfg_path:
            candidates.append(Path(cfg_path))
        here = BASE_DIR
        candidates += [
            here/"pcsx2-qt.exe", here/"pcsx2.exe", here/"PCSX2/pcsx2-qt.exe", here/"pcsx2/pcsx2-qt.exe",
            here/"emulators/pcsx2/pcsx2-qt.exe", here/"emulators/PCSX2/pcsx2-qt.exe",
            Path(r"C:/Program Files/PCSX2/pcsx2-qt.exe"), Path(r"C:/Program Files (x86)/PCSX2/pcsx2-qt.exe"),
            Path.home()/"AppData/Local/PCSX2/pcsx2-qt.exe",
            Path.home()/"Documents/PCSX2/pcsx2-qt.exe",
            Path.home()/"OneDrive/Documentos/PCSX2/pcsx2-qt.exe",
        ]
        for root in [Path.home()/"Desktop", Path.home()/"OneDrive/Desktop", Path.home()/"Documents", Path.home()/"OneDrive/Documentos", Path("C:/")]:
            if root.exists():
                try:
                    depth = 2 if str(root) == "C:\\" else 4
                    for name in ("pcsx2-qt.exe","pcsx2x64.exe","pcsx2.exe"):
                        for hit in root.rglob(name):
                            candidates.append(hit)
                            if len(candidates) > 60: break
                        if len(candidates) > 60: break
                except Exception:
                    pass
        seen=set()
        for c in candidates:
            try:
                ps = str(c)
                k = ps.lower()
                if k in seen: continue
                seen.add(k)
                if c.exists() and c.is_file():
                    return ps
            except Exception:
                pass
        for name in ("pcsx2-qt.exe","pcsx2x64-avx2.exe","pcsx2.exe"):
            w = shutil.which(name)
            if w: return w
        return ""

    def launch_ps2(self, game, path: Path, name: str):
        exe = self._find_pcsx2()
        if not exe:
            choice = QMessageBox.question(self, "PCSX2 não encontrado",
                "Para rodar jogos de PS2 (como The Simpsons: Hit & Run) o Ritmada Arcade usa o PCSX2.\n\n"
                "Não encontrei o PCSX2 instalado. Deseja localizar o pcsx2-qt.exe agora?\n\n"
                "Se ainda não tem: baixe em https://pcsx2.net/downloads e configure o BIOS de PS2 no PCSX2.",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
            if choice == QMessageBox.Yes:
                picked, _ = QFileDialog.getOpenFileName(self, "Selecionar pcsx2-qt.exe", str(Path.home()), "PCSX2 (pcsx2-qt.exe pcsx2.exe);;Executavel (*.exe);;Todos (*.*)")
                if picked:
                    self.cfg["pcsx2_path"] = picked
                    save_config(self.cfg)
                    exe = picked
                else:
                    return
            else:
                return
        args = [exe]
        if self.cfg.get("pcsx2_fullscreen"):
            args.append("-fullscreen")
        args += ["-nogui", "--", str(path)]
        try:
            subprocess.Popen(args, cwd=str(Path(exe).parent))
        except Exception as e:
            QMessageBox.warning(self, "Erro ao abrir PCSX2", f"Falha ao iniciar:\n{exe}\n\n{e}")
            return
        self.current_game=game
        self.game_title.setText(name)
        self.game_meta.setText(f"PlayStation 2 (PCSX2)  |  {pretty_size(path.stat().st_size) if path.exists() else ''}  |  {path}")
        self.status_label.setText(f"Status: rodando no PCSX2 - {name}")
        self.statusBar().showMessage(f"PS2 via PCSX2: {name}")
        self.fav_btn.setEnabled(True); self.reload_btn.setEnabled(True); self._sync_fav_btn()
        game["lastPlayed"]=datetime.now().isoformat(timespec="seconds"); game["plays"]=int(game.get("plays") or 0)+1
        try: game["size"]=path.stat().st_size
        except Exception: pass
        save_library(self.library); self.refresh_library(); self._reselect_game(game.get("id"))
        self.show_cover(game)
        if self.cfg.get("auto_cover", True) and not (game.get("cover") and Path(game.get("cover")).exists()):
            self.fetch_cover_async(game)
        self.web.setHtml(f"""<html><body style='background:#0b0f17;color:#e8edf5;font-family:Segoe UI,Arial;display:flex;align-items:center;justify-content:center;height:100vh;margin:0'>
        <div style='text-align:center;max-width:720px;padding:24px'>
        <div style='font-size:28px;color:#7ef0c0;font-weight:700;margin-bottom:10px'>Rodando no PCSX2</div>
        <div style='font-size:16px;opacity:.9;margin-bottom:18px'>{name}</div>
        <div style='font-size:13px;opacity:.7;line-height:1.6'>O jogo PS2 foi aberto no PCSX2 (emulador externo).<br>Se o PCSX2 pedir BIOS, configure o BIOS de PS2 no PCSX2.<br>ISO: {path}</div>
        </div></body></html>""")

    def launch_game(self, game):
        if not game: return
        path=Path(game.get("path",""))
        if not path.exists():
            QMessageBox.warning(self,"ROM nao encontrada",f"O arquivo nao existe mais:\n{path}"); return
        core=game.get("core") or detect_core(str(path)) or "nes"
        name=game.get("name") or path.stem
        if core == "ps2":
            self.launch_ps2(game, path, name)
            return
        rom_url=self.server.base_url + "/rom?path=" + urllib.parse.quote(str(path), safe="")
        params={"rom":rom_url,"core":core,"name":name,"profile":self.cfg.get("active_profile","padrao"),
                "theme":self.cfg.get("theme","classic"),"scanlines":"1" if self.cfg.get("scanlines",True) else "0",
                "volume":str(self.cfg.get("volume",0.8)),"mute":"1" if self.cfg.get("mute",False) else "0",
                "shader":self.cfg.get("shader",""),"aspect":self.cfg.get("aspect_ratio","core")}
        url=QUrl(self.server.base_url + "/app/player.html?" + urllib.parse.urlencode(params))
        self.web.setUrl(url)
        self.current_game=game
        self.game_title.setText(name)
        self.game_meta.setText(f"{CORE_LABELS.get(core,core)}  |  {pretty_size(path.stat().st_size)}  |  {path}")
        self.status_label.setText(f"Status: rodando {name}")
        self.statusBar().showMessage(f"Rodando: {name} [{CORE_LABELS.get(core,core)}]")
        self.fav_btn.setEnabled(True); self.reload_btn.setEnabled(True); self._sync_fav_btn()
        game["lastPlayed"]=datetime.now().isoformat(timespec="seconds"); game["plays"]=int(game.get("plays") or 0)+1
        try: game["size"]=path.stat().st_size
        except Exception: pass
        save_library(self.library); self.refresh_library(); self._reselect_game(game.get("id"))
        self.show_cover(game)
        if self.cfg.get("auto_cover", True) and not (game.get("cover") and Path(game.get("cover")).exists()):
            self.fetch_cover_async(game)

    def _reselect_game(self, game_id):
        for i in range(self.list_widget.count()):
            item=self.list_widget.item(i)
            if item.data(Qt.UserRole)==game_id:
                self.list_widget.setCurrentItem(item); break

    def reload_current(self):
        if self.current_game: self.launch_game(self.current_game)

    def toggle_favorite_current(self):
        if not self.current_game: return
        self.current_game["favorite"]=not self.current_game.get("favorite", False)
        save_library(self.library); self._sync_fav_btn(); self.refresh_library(); self._reselect_game(self.current_game.get("id"))

    def _sync_fav_btn(self):
        self.fav_btn.setText("★ Favorito" if (self.current_game and self.current_game.get("favorite")) else "☆ Favoritar")

    def toggle_fullscreen(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def _handle_fullscreen_request(self, request):
        request.accept(); (self.showFullScreen() if request.toggleOn() else self.showNormal())

    def open_in_explorer(self, path: Path):
        path.mkdir(parents=True, exist_ok=True)
        try: os.startfile(str(path))
        except Exception: subprocess.Popen(["explorer", str(path)])

    def open_settings(self):
        dlg = SettingsDialog(self, self.cfg, load_profiles())
        if dlg.exec() == QDialog.Accepted:
            self.cfg = dlg.get_config(); save_config(self.cfg); self.profiles = load_profiles()
            self.apply_theme(self.cfg.get("theme","arcade_green"))
            self.statusBar().showMessage("Configurações salvas. O próximo jogo abrirá com as novas configurações.")

    # ---------- context menu ----------
    def show_item_menu(self, pos):
        item=self.list_widget.itemAt(pos)
        if not item: return
        game=self._find_game(item.data(Qt.UserRole))
        if not game: return
        menu=QMenu(self)
        act_play=menu.addAction("Jogar")
        act_fav=menu.addAction("Favoritar/Desfavoritar")
        act_cover=menu.addAction("Baixar/gerar capa")
        act_open=menu.addAction("Abrir pasta do jogo")
        menu.addSeparator()
        act_remove=menu.addAction("Remover da biblioteca")
        act_delete=menu.addAction("Remover + apagar arquivo ROM")
        action=menu.exec(self.list_widget.mapToGlobal(pos))
        if action==act_play: self.launch_game(game)
        elif action==act_fav:
            game["favorite"]=not game.get("favorite",False); save_library(self.library)
            if self.current_game and self.current_game.get("id")==game.get("id"): self._sync_fav_btn()
            self.refresh_library(); self._reselect_game(game.get("id"))
        elif action==act_cover:
            game["cover"]=""; save_library(self.library); self.fetch_cover_async(game); self.statusBar().showMessage("Buscando capa...")
        elif action==act_open:
            p=Path(game.get("path",""))
            if p.exists(): subprocess.Popen(["explorer","/select,",str(p)])
            else: self.open_in_explorer(p.parent)
        elif action==act_remove:
            self.library=[g for g in self.library if g.get("id")!=game.get("id")]; save_library(self.library); self.refresh_library()
        elif action==act_delete:
            ok=QMessageBox.question(self,"Apagar ROM",f"Isso vai apagar o arquivo do disco:\n{game.get('path')}\n\nTem certeza?",QMessageBox.Yes|QMessageBox.No,QMessageBox.No)
            if ok==QMessageBox.Yes:
                try:
                    p=Path(game.get("path",""))
                    if p.exists(): p.unlink()
                except Exception as e: QMessageBox.warning(self,"Erro ao apagar",str(e))
                self.library=[g for g in self.library if g.get("id")!=game.get("id")]; save_library(self.library); self.refresh_library()

    # ---------- drag & drop ----------
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls(): event.acceptProposedAction()
    def dropEvent(self, event):
        urls=event.mimeData().urls()
        if not urls: return
        core=self.system_combo.currentData(); last=None; imported=0
        for u in urls:
            if not u.isLocalFile(): continue
            p=Path(u.toLocalFile())
            if p.is_dir():
                for f in sorted(p.rglob("*")):
                    if f.is_file() and f.suffix.lower() in EXT_TO_CORE:
                        g=self.upsert_game(str(f), core)
                        if g: imported+=1; last=g
            elif p.is_file():
                g=self.upsert_game(str(p), core)
                if g: imported+=1; last=g
        if imported:
            self.statusBar().showMessage(f"{imported} item(ns) importado(s).")
            if last and imported==1: self.launch_game(last)
        event.acceptProposedAction()


def main():
    ensure_dirs()
    server = LocalServer(); server.start()
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")
    cfg = load_config()
    t = THEMES.get(cfg.get("theme","arcade_green"), THEMES["arcade_green"])
    pal = QPalette()
    pal.setColor(QPalette.Window, QColor(t["bg"])); pal.setColor(QPalette.WindowText, QColor(t["text"]))
    pal.setColor(QPalette.Base, QColor(t["surface"])); pal.setColor(QPalette.AlternateBase, QColor(t["sidebar"]))
    pal.setColor(QPalette.Text, QColor(t["text"])); pal.setColor(QPalette.Button, QColor(t["surface"]))
    pal.setColor(QPalette.ButtonText, QColor(t["text"])); pal.setColor(QPalette.Highlight, QColor(t["accent2"]))
    pal.setColor(QPalette.HighlightedText, QColor("#ffffff")); pal.setColor(QPalette.PlaceholderText, QColor(t["muted"]))
    app.setPalette(pal)
    win = MainWindow(server); win.show()
    code = app.exec(); server.stop(); sys.exit(code)

if __name__ == "__main__":
    main()
