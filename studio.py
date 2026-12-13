"""Render a reproducible vertical ranking animation from annual observations."""
from __future__ import annotations
import argparse
import csv
import math
import subprocess
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator


@dataclass(frozen=True)
class Observation:
    edition: int
    rank: int
    key: str
    name: str
    value: int
    estimate: bool
    source: str


def read_csv(path: Path, top: int):
    groups = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            estimate = row["estimate"].strip().lower()
            if estimate not in ("true", "false"):
                raise ValueError("estimate must be true or false")
            obs = Observation(int(row["edition"]), int(row["rank"]),
                              row["key"].strip(), row["name"].strip(),
                              int(row["value"]), estimate == "true", row["source"].strip())
            if obs.value < 0 or not obs.key or not obs.name or not obs.source:
                raise ValueError("Rows require nonnegative values, identifiers, names and sources")
            groups[obs.edition].append(obs)
    if len(groups) < 2:
        raise ValueError("At least two editions are required")
    for y, rows in groups.items():
        rows.sort(key=lambda r: r.rank)
        if (len(rows) != top or [r.rank for r in rows] != list(range(1, top + 1))
                or len({r.key for r in rows}) != top
                or any(a.value < b.value for a, b in zip(rows, rows[1:]))):
            raise ValueError(f"Edition {y} must contain {top} distinct, descending ranked rows")
    return dict(sorted(groups.items()))


@dataclass(frozen=True)
class State:
    edition: int
    next_edition: int
    progress: float
    rows: tuple
    values: dict
    membership: dict


class Timeline:
    def __init__(self, groups, fps=30, seconds_per_step=3, hold=2):
        if fps < 1 or seconds_per_step <= 0 or hold < 0:
            raise ValueError("Invalid timing")
        self.groups = groups
        self.editions = list(groups)
        self.step = max(2, round(fps * seconds_per_step))
        self.end = self.step * (len(groups) - 1)
        self.frames = self.end + max(1, round(hold * fps))
        self.tables = [{o.key: o for o in groups[y]} for y in self.editions]
        # Fit only consecutive reported observations. Never bridge missing years.
        self.curves = {}
        keys = {o.key for rows in groups.values() for o in rows}
        for key in keys:
            idx = np.array([i for i, rows in enumerate(self.tables) if key in rows])
            for run in np.split(idx, np.where(np.diff(idx) != 1)[0] + 1):
                if len(run) > 1:
                    fit = PchipInterpolator(run * self.step, [self.tables[i][key].value for i in run])
                    for i in run[:-1]:
                        self.curves[int(i), key] = fit

    def state(self, frame):
        f = min(self.end, max(0, frame))
        i = min(len(self.editions) - 2, f // self.step)
        t = (f - i * self.step) / self.step
        a, b = self.tables[i], self.tables[i + 1]
        active = a if t < .5 else b
        values, membership = {}, {}
        for key, obs in active.items():
            if t in (0, 1):
                values[key] = obs.value
            elif key in a and key in b:
                values[key] = float(self.curves[i, key](f))
            else:
                values[key] = obs.value
                membership[key] = "IN" if key not in a else "OUT"
        if t in (0, 1):
            rows = tuple(active.values())
        else:
            rows = tuple(sorted(active.values(), key=lambda r: (-values[r.key], r.rank)))
        return State(self.editions[i], self.editions[i + 1], t, rows, values, membership)


PALETTE = ["#137fa8", "#0c9483", "#7566b8", "#d18b30", "#b65a65", "#526c9c"]
PAPER, INK, SUB, ACCENT = "#f4f6f9", "#14263b", "#53697f", "#087e83"
W, H = 1080, 1350


@lru_cache(maxsize=128)
def font(size, bold):
    names = ["DejaVuSans-Bold.ttf", "Arial Bold.ttf"] if bold else ["DejaVuSans.ttf", "Arial.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def text(draw, x, y, value, size, color=INK, anchor="lm", limit=1000, bold=True):
    while size > 11 and font(size, bold).getlength(value) > limit:
        size -= 1
    draw.text((x, y), value, font=font(size, bold), fill=color, anchor=anchor)


class Renderer:
    def __init__(self, timeline, title, unit, source, synthetic=False, logo_dir=None):
        self.timeline, self.title, self.unit, self.source = timeline, title, unit, source
        self.synthetic = synthetic
        self.logo_dir = Path(logo_dir).resolve() if logo_dir else None
        self.scale = max(1, max(o.value for rows in timeline.groups.values() for o in rows))
        self.top = len(next(iter(timeline.groups.values())))
        self.height = min(71, 915 // self.top)
        self.keys = sorted({o.key for rows in timeline.groups.values() for o in rows})
        self.states = [timeline.state(n) for n in range(timeline.frames)]
        self.changes = [[] for _ in range(self.top)]
        for n in range(1, len(self.states)):
            for j, (a, b) in enumerate(zip(self.states[n-1].rows, self.states[n].rows)):
                if a.key != b.key:
                    self.changes[j].append((n, a, b))

    @lru_cache(maxsize=256)
    def logo(self, key):
        if self.logo_dir is None or not key.replace("-", "").replace("_", "").isalnum():
            return None
        path = (self.logo_dir / (key + ".png")).resolve()
        if path.parent != self.logo_dir or not path.is_file():
            return None
        with Image.open(path) as img:
            img = img.convert("RGBA")
            img.thumbnail((113, self.height - 12))
            return img

    def row(self, obs, rank, state):
        h = self.height
        img = Image.new("RGB", (W-28, h), "#edf1f6" if rank % 2 == 0 else PAPER)
        d = ImageDraw.Draw(img)
        value = state.values.get(obs.key, obs.value)
        label = state.membership.get(obs.key, f"{round(value):,}")
        if obs.estimate and label not in ("IN", "OUT"):
            label += "*"
        col = PALETTE[self.keys.index(obs.key) % len(PALETTE)]
        text(d, 42, h//2, f"{rank+1:02}", 29, SUB, "mm")
        text(d, 73, h//2, obs.name, 34, limit=226)
        x = 315
        end = x + round(410 * value / self.scale)
        if end > x:
            d.rounded_rectangle((x, h//2-14, end, h//2+14), 12, fill=col)
        logo = self.logo(obs.key)
        if logo:
            img.paste(logo, (end, h//2-logo.height//2), logo)
        text(d, 1023, h//2, label, 33, INK, "rm", 180)
        return img

    def frame(self, n):
        state = self.states[n]
        img = Image.new("RGB", (W, H), PAPER)
        d = ImageDraw.Draw(img)
        text(d, 26, 36, "SYNTHETIC DEMO" if self.synthetic else "ANNUAL RANKINGS", 26, ACCENT)
        text(d, 26, 104, self.title, 52, limit=720)
        yr = (str(state.edition) if state.progress == 0 else str(state.next_edition)
              if state.progress == 1 else f"{state.edition} → {str(state.next_edition)[-2:]}")
        text(d, 1050, 101, yr, 55, ACCENT, "rm", 310)
        text(d, 1052, 151, self.unit.upper(), 24, SUB, "rm")
        for j, obs in enumerate(state.rows):
            card = self.row(obs, j, state)
            # Preserve observed ranking checkpoints; clip moving contents inside each slot.
            near = [c for c in self.changes[j] if abs(c[0] - n) <= 3]
            if len(near) == 1 and min(n % self.timeline.step, self.timeline.step - n % self.timeline.step) > 2:
                p, old, new = near[0]
                q = min(1, max(0, (n - p + 3) / 6))
                q = q*q*(3-2*q)
                shift = round(self.height*q)
                card.paste(self.row(old, j, state), (0, -shift))
                card.paste(self.row(new, j, state), (0, self.height-shift))
            img.paste(card, (14, 180+j*self.height))
        p = min(1, n/self.timeline.end)
        d.line((32, 1120, 1048, 1120), fill="#b6c7d5", width=4)
        if p > 0:
            d.line((32, 1120, 32+1016*p, 1120), fill=ACCENT, width=5)
        y = state.next_edition if state.progress == 1 else state.edition
        values = [o.value for o in self.timeline.groups[y]]
        d.rounded_rectangle((24, 1150, 1056, 1287), 15, fill=INK)
        text(d, 44, 1180, f"{y} EDITION — REPORTED OBSERVATIONS", 27, "#69e9dd")
        text(d, 44, 1220, "GAP BETWEEN #1 & #2", 25, "#c5d4e1")
        text(d, 44, 1260, f"{values[0]-values[1]:,}", 43, PAPER)
        text(d, 560, 1220, f"RANK {self.top} VOLUME", 25, "#c5d4e1")
        text(d, 560, 1260, f"{values[-1]:,}", 43, PAPER)
        text(d, 26, 1308, self.source, 24, SUB, limit=1025, bold=False)
        text(d, 26, 1332, "* Estimate | IN/OUT: ranking membership | transitions illustrative",
             23, SUB, limit=1025, bold=False)
        return img


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--output", type=Path, default=Path("output/ranking.mp4"))
    p.add_argument("--title", default="Top 15 forwarders")
    p.add_argument("--unit", default="metric tons")
    p.add_argument("--source", required=True)
    p.add_argument("--top", type=int, default=15, choices=range(2, 16), metavar="2-15")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--seconds-per-step", type=float, default=3)
    p.add_argument("--hold", type=float, default=3)
    p.add_argument("--synthetic", action="store_true")
    p.add_argument("--logos", help="Optional directory of caller-authorized PNGs, named by CSV key")
    p.add_argument("--snapshot", type=int, help="Save a PNG at the specified edition rather than rendering a video")
    args = p.parse_args(argv)
    groups = read_csv(args.input, args.top)
    timeline = Timeline(groups, args.fps, args.seconds_per_step, args.hold)
    renderer = Renderer(timeline, args.title, args.unit, args.source, args.synthetic, args.logos)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.snapshot is not None:
        renderer.frame(timeline.editions.index(args.snapshot)*timeline.step).save(args.output)
        return
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(args.fps), "-i", "-", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", str(args.output)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for n in range(timeline.frames):
            proc.stdin.write(renderer.frame(n).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg encoding failed")


if __name__ == "__main__":
    main()
