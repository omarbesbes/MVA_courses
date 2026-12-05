"""Saving helper for the figures of report V2 (report_v2/figures)."""
import os
from rh.plotstyle import PNG_DIR

TALK = os.environ.get("TALK") == "1"   # TALK=1: slide-size version, written to slides_v2/figures
V2_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..",
                                      "slides_v2" if TALK else "report_v2", "figures"))


def save_v2(fig, name):
    os.makedirs(V2_DIR, exist_ok=True)
    os.makedirs(PNG_DIR, exist_ok=True)
    fig.savefig(os.path.join(V2_DIR, name + ".pdf"))
    fig.savefig(os.path.join(PNG_DIR, name + ".png"), dpi=200, format="png")
    print("saved", os.path.join(V2_DIR, name + ".pdf"))
