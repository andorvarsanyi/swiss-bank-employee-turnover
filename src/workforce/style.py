"""Chart style: the colours of the Power BI dashboard, so all figures look like one project."""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[2]
FIGURES = ROOT / "reports" / "figures"

NAVY, BLUE, PALE = "#0D4FBD", "#118DFF", "#C6E3FF"
RED, CRIMSON, ROSE = "#A30024", "#DC143C", "#F7C7D0"
GREEN, BAD = "#107C41", "#C50F1F"              # better and worse, as on the dashboard
INK, MUTED, GREY, LIGHT = "#252423", "#605E5C", "#A6A8AB", "#E1E3E3"


def _fonts() -> list[str]:
    """Segoe UI where installed (Windows), otherwise the closest free font."""
    installed = {f.name for f in font_manager.fontManager.ttflist}
    return [f for f in ("Segoe UI", "Noto Sans", "Inter") if f in installed][:1] + ["DejaVu Sans"]


def apply() -> None:
    mpl.rcParams.update({
        "font.family": _fonts(), "font.size": 11,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 160, "figure.dpi": 90,
        "axes.edgecolor": LIGHT, "axes.labelcolor": MUTED, "text.color": INK,
        "xtick.color": MUTED, "ytick.color": MUTED, "xtick.major.size": 0, "ytick.major.size": 0,
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#EEF0F0", "axes.axisbelow": True,
        "legend.frameon": False,
    })


def title(fig, headline: str, sub: str, top: float = 0.84) -> None:
    """Headline states the finding; the line below says what is plotted."""
    fig.subplots_adjust(top=top)
    height = fig.get_figheight()
    fig.text(0.02, 1 - 0.12 / height, headline, fontsize=15, fontweight="bold", va="top")
    fig.text(0.02, 1 - 0.47 / height, sub, fontsize=10.5, color=MUTED, va="top")


def save(fig, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"{name}.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig) if not mpl.is_interactive() else None
