from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"

for folder in (PROCESSED, FIGURES, MODELS, REPORTS):
    folder.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
FIG_DPI = 130

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
