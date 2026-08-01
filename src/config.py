from pathlib import Path
import matplotlib as mpl
import shutil

# =========================================================
# PROJECT PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

ASSETS_DIR = BASE_DIR / "assets"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

# =========================================================
# INPUT FILES
# =========================================================

def safe_path(path: Path):
    return path if path.exists() else None


CSV_FILE = safe_path(ASSETS_DIR / "PYTHON_DATA.csv")
for ext in (".jpg", ".jpeg", ".png", ".webp", ".JPEG", ".JPG"):
    path = ASSETS_DIR / f"BACKGROUND{ext}"
    if path.exists():
        BACKGROUND_IMAGE = safe_path(path)
        break
else:
    BACKGROUND_IMAGE = None
AUDIO_FILE = safe_path(ASSETS_DIR / "MUSIC.mp3")

# =========================================================
# OUTPUT FILES
# =========================================================

VIDEO_OUTPUT = OUTPUT_DIR / "raw.mp4"
VIDEO_ZOOM_OUTPUT = OUTPUT_DIR / "zoom.mp4"
FINAL_OUTPUT = OUTPUT_DIR / "final.mp4"

# =========================================================
# FFMPEG
# =========================================================

FFMPEG_PATH = shutil.which("ffmpeg")

if not FFMPEG_PATH:
    raise RuntimeError("FFmpeg not found in PATH")

mpl.rcParams["animation.ffmpeg_path"] = FFMPEG_PATH

# =========================================================
# VIDEO SETTINGS
# =========================================================

FPS = 60
DPI = 200
BITRATE = 8000

# =========================================================
# ANIMATION TIMING (BASE)
# =========================================================

BASE_FRAMES = 900  # main animation duration (~15s at 60fps)

# Hold AFTER second line finishes
HOLD_FRAMES = 120  # 2 seconds pause

# Fade out
FADE_FRAMES = 120  # 2 seconds fade

# =========================================================
# LINE TIMING (IMPORTANT FIX)
# =========================================================

# line 1 starts at 2s
LINE1_DELAY = int(2 * FPS)

# line 2 starts at 5s
LINE2_DELAY = int(5 * FPS)

# difference between lines (3s)
LINE_OFFSET_FRAMES = LINE2_DELAY - LINE1_DELAY

# line 1 ends at BASE
LINE1_END = BASE_FRAMES

# line 2 ends later (so it does NOT finish with line 1)
LINE2_END = BASE_FRAMES + LINE_OFFSET_FRAMES

# =========================================================
# TOTAL DURATION (CRITICAL)
# =========================================================

TOTAL_FRAMES = (
    LINE2_END +
    HOLD_FRAMES +
    FADE_FRAMES
)

DURATION = TOTAL_FRAMES / FPS

# =========================================================
# VALIDATION (DEBUG SAFETY)
# =========================================================

print("=== CONFIG DEBUG ===")
print("FPS:", FPS)
print("TOTAL_FRAMES:", TOTAL_FRAMES)
print("DURATION (s):", round(DURATION, 2))
print("LINE1_END:", LINE1_END)
print("LINE2_END:", LINE2_END)
print("====================")