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
    "S00_Intro": "Introduction: from static to dynamic optimal transport",
    "S01_Distributions": "Distributions as piles of mass",
    "S02_Maps": "Maps, couplings and W₂² (the running example: 17)",
    "S03_McCann": "McCann's interpolation, the shortest path",
    "S04_Velocity": "Particles and their velocity field",
    "S05_Continuity": "The continuity equation: mass is conserved",
    "S06_ManyVelocities": "Many velocities move the same densities; gradients are the cheapest",
    "S07_OneParticle": "One particle: action and squared distance",
    "S08_Theorem": "The Benamou–Brenier theorem",
    "S09_Proof": "Why it holds: two inequalities",
    "S10_Paths": "Five paths between two bells, five actions",
    "S11_Convex": "Momentum makes the problem convex",
    "S12_Solver": "A grid solver (Douglas–Rachford)",
    "S13_Dual": "The dual: prices and the Hamilton–Jacobi inequality",
    "S14_Recap1": "Recap of part 1",
    "S15_Intro2": "Introduction: generating new data",
    "S16_Generative": "Generative models: from noise to data",
    "S17_CondExp": "Conditional expectation, the best guess",
    "S18_FMIdea": "Flow matching: average the velocities of straight trips",
    "S19_FMWhy": "Why the averaged field moves the right densities",
    "S20_TwoAtoms": "Two points: the field computed exactly",
    "S21_Training": "Training and sampling",
    "S22_CostChain": "Is flow matching optimal transport? A chain of costs",
    "S23_Score": "The score of a density",
    "S24_Tweedie": "Tweedie's formula: denoising is the score",
    "S25_ScoreVelocity": "Score and velocity: one gives the other",
    "S26_Sampling": "Sampling with or without noise; schedules",
    "S27_WhyCare": "Two questions; Brenier's test for linear maps",
    "S28_Line": "On a line, flow matching is optimal",
    "S29_Gaussians": "Gaussians in the plane: the hidden rotation",
    "S30_Symmetry": "Changes of coordinates: flow matching follows them all, optimality does not",
    "S31_Couplings": "Better couplings: optimal pairs in each batch, reflow",
    "S32_Atoms": "Three points: the cells of the generated data",
    "S33_Schrodinger": "Schrödinger bridges: entropic optimal transport in motion",
    "S34_Multimarginal": "Many marginals and barycenters",
    "S35_Summary": "Summary of the lecture",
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
