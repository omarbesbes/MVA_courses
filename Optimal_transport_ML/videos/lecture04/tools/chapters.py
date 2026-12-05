"""The README chapter table of one part of the film: the start time of every scene, computed by adding up
the durations of the rendered scene videos (ffprobe), with the section each scene belongs to.

    python tools/chapters.py scenes_part1.txt            # 1080p30 renders (the final film)
    python tools/chapters.py scenes_part2.txt --quality 480p15
"""
import argparse
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent

# one line per scene, as it reads in the README
TITLES = {
    "S00_Intro": "Introduction: how to check that a plan is the cheapest",
    "S01_Transport": "The transport problem, recalled (the shipping example: 4.4)",
    "S02_Prices": "A shipping company's prices: the dual problem",
    "S03_WeakDuality": "Weak duality: a bill never exceeds a cost",
    "S04_StrongDuality": "Strong duality, and where the dual comes from",
    "S05_Slackness": "Complementary slackness; improving a plan around a cycle",
    "S06_Rates": "What prices mean: shifts and marginal costs",
    "S07_General": "Duality for distributions (the running example: 1/9)",
    "S08_Slack": "The slack landscape; two bells",
    "S09_CTransform": "c-transforms: the best answer to a price list",
    "S10_SemiDual": "One potential is enough: the semi-dual",
    "S11_Algebra": "Rules of c-transforms (exercise 3)",
    "S12_Alternate": "Alternating best answers can stall",
    "S13_Lipschitz": "c-transforms are as regular as the cost",
    "S14_Recap1": "Summary of part 1",
    "S15_Intro2": "Introduction to part 2: what duality gives",
    "S16_Brenier": "Brenier's theorem: the optimal plan is a gradient map",
    "S17_Simplify": "Rewriting the dual for the squared distance",
    "S18_Legendre": "The Legendre transform",
    "S19_BrenierProof": "Why Brenier's theorem holds; a counterexample",
    "S20_SemiDiscrete": "Transport onto finitely many points: Laguerre cells",
    "S21_Gradient": "Finding the prices by gradient ascent",
    "S22_Quantization": "Quantization and Lloyd's algorithm",
    "S23_KR": "The W1 distance and its dual (Kantorovich–Rubinstein)",
    "S24_TV": "W1 against total variation (exercises 1 and 2)",
    "S25_Generative": "Generative models: why Jensen–Shannon fails",
    "S26_WGAN": "Wasserstein GANs: the critic is a potential",
    "S27_Summary": "Summary of the lecture",
}


def scene_sections():
    """{scene: 'number title'} from the first self.section(...) call of every scene class."""
    out = {}
    for f in HERE.glob("scenes_*.py"):
        cur = None
        for line in f.read_text().splitlines():
            m = re.match(r"class (S\d\d_\w+)\(", line)
            if m:
                cur = m.group(1)
                continue
            m = re.search(r'section\("([^"]*)",\s*"([^"]*)"\)', line)
            if cur and m and cur not in out:
                out[cur] = f"{m.group(1)} · {m.group(2)}" if m.group(1) else m.group(2)
    return out


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(path)], capture_output=True, text=True, check=True)
    return float(r.stdout)


def clock(s):
    s = int(round(s))
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenes_file")
    ap.add_argument("--quality", default="1080p30")
    ap.add_argument("--media", default="media")
    a = ap.parse_args()
    sections = scene_sections()
    entries = [l.strip() for l in (HERE / a.scenes_file).read_text().splitlines()
               if l.strip() and not l.lstrip().startswith("#")]
    t = 0.0
    print("| Starts at | Section | Scene |")
    print("|---|---|---|")
    for e in entries:
        f, s = e.split(":")
        print(f"| {clock(t)} | {sections.get(s, '')} | {TITLES.get(s, s)} |")
        t += duration(HERE / a.media / s / "videos" / f / a.quality / f"{s}.mp4")
    print(f"\ntotal {clock(t)} ({t:.1f} s)")


if __name__ == "__main__":
    main()
