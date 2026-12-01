"""Shared print layout, overlap checks, exports, and contact sheets."""

from __future__ import annotations
import itertools
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.transforms import Bbox
from PIL import Image, ImageDraw, ImageFont

INK, SECONDARY, GRAY, FILL, PAPER = (
    "#171717",
    "#555555",
    "#999999",
    "#D8D4CA",
    "#F5F3EC",
)
PALETTE = dict(ink=INK, secondary=SECONDARY, gray=GRAY, fill=FILL, paper=PAPER)
WIDTH = 5.6


def canvas(title, subtitle, height):
    fig = plt.figure(figsize=(WIDTH, height))
    # Physical spacing remains constant for charts of different heights.
    fig.text(0.035, 1 - 0.12 / height, title, va="top", fontfamily="serif", fontsize=17)
    fig.text(
        0.035,
        1 - 0.49 / height,
        subtitle,
        va="top",
        fontsize=11,
        color=SECONDARY,
        linespacing=1.3,
    )
    return fig


def note(fig, text):
    fig.text(
        0.035,
        0.10 / fig.get_figheight(),
        text,
        fontsize=10,
        va="bottom",
        color=SECONDARY,
        linespacing=1.3,
    )


def editorial_axis(fig, rect, grid="x"):
    ax = fig.add_axes(rect)
    if grid:
        ax.grid(axis=grid)
    return ax


def diagram_axis(fig, rect):
    ax = fig.add_axes(rect)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    return ax


def box(ax, rect, title, detail="", dark=False, title_size=12, detail_size=10.5):
    """Rectangular editorial node, with physical padding and checked text fit."""
    x, y, w, h = rect
    patch = Rectangle(
        (x, y), w, h, facecolor=INK if dark else "none", edgecolor=INK, linewidth=0.7
    )
    ax.add_patch(patch)
    color = PAPER if dark else INK
    if detail:
        a = ax.text(
            x + w / 2,
            y + h * 0.70,
            title,
            ha="center",
            va="center",
            fontsize=title_size,
            fontweight="bold",
            color=color,
        )
        b = ax.text(
            x + w / 2,
            y + h * 0.31,
            detail,
            ha="center",
            va="center",
            fontsize=detail_size,
            color=color,
            linespacing=1.35,
        )
        texts = [a, b]
    else:
        texts = [
            ax.text(
                x + w / 2,
                y + h / 2,
                title,
                ha="center",
                va="center",
                fontsize=title_size,
                color=color,
                linespacing=1.4,
            )
        ]
    for t in texts:
        t._poster_container = (ax, rect)
    return patch


def arrow(ax, start, end, via=None):
    if via:
        pts = [start] + via + [end]
        for a, b in zip(pts[:-2], pts[1:-1]):
            ax.add_line(Line2D([a[0], b[0]], [a[1], b[1]], color=SECONDARY, lw=0.8))
        start = pts[-2]
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=10,
            color=SECONDARY,
            lw=0.8,
            shrinkA=0,
            shrinkB=0,
        )
    )


def drawn_texts(fig):
    items = list(fig.texts)
    for ax in fig.axes:
        if not ax.get_visible():
            continue
        items.extend(ax.texts)
        if ax.axison:
            items.extend([ax.title, ax.xaxis.label, ax.yaxis.label])
            items.extend(ax.get_xticklabels())
            items.extend(ax.get_yticklabels())
        legend = ax.get_legend()
        if legend:
            items.extend(legend.get_texts())
    return [t for t in items if t.get_visible() and t.get_text().strip()]


def check_layout(fig, name):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    texts = drawn_texts(fig)
    bounds = []
    for t in texts:
        b = t.get_window_extent(renderer)
        if b.width == 0 or b.height == 0:
            continue
        assert (
            b.x0 >= -1
            and b.y0 >= -1
            and b.x1 <= fig.bbox.width + 1
            and b.y1 <= fig.bbox.height + 1
        ), (name, "outside canvas", t.get_text())
        if hasattr(t, "_poster_container"):
            ax, (x, y, w, h) = t._poster_container
            lo = ax.transData.transform((x, y))
            hi = ax.transData.transform((x + w, y + h))
            assert (
                b.x0 >= lo[0] + 1
                and b.x1 <= hi[0] - 1
                and b.y0 >= lo[1] + 1
                and b.y1 <= hi[1] - 1
            ), (
                name,
                "outside node",
                t.get_text(),
                (b.x0, b.y0, b.x1, b.y1),
                lo.tolist(),
                hi.tolist(),
            )
        bounds.append((t, b))
    overlaps = []
    for (a, ba), (b, bb) in itertools.combinations(bounds, 2):
        inter = Bbox.intersection(ba, bb)
        if inter and inter.width > 1 and inter.height > 1:
            overlaps.append([a.get_text(), b.get_text()])
    assert not overlaps, (name, "overlapping text", overlaps)
    return {
        "visible_texts": len(bounds),
        "text_overlaps": 0,
        "out_of_bounds": 0,
        "minimum_font_pt": min(t.get_fontsize() for t, _ in bounds),
    }


class Exporter:
    def __init__(self, root, dpi):
        self.root = Path(root)
        self.dpi = dpi
        self.records = []
        self.checks = []
        self.root.mkdir(parents=True, exist_ok=True)

    def save(
        self, fig, name, directory, sources, fields, scope, values=None, design=None
    ):
        check = check_layout(fig, name)
        dest = self.root / directory
        dest.mkdir(parents=True, exist_ok=True)
        for ext in ("svg", "png"):
            path = dest / f"{name}.{ext}"
            fig.savefig(
                path,
                dpi=self.dpi,
                transparent=True,
                metadata={"Date": None} if ext == "svg" else None,
            )
            if ext == "svg":
                # Trim Matplotlib's path whitespace; does not change vector geometry.
                path.write_text(
                    "\n".join(line.rstrip() for line in path.read_text().splitlines())
                    + "\n"
                )
        record = dict(
            name=name,
            directory=directory,
            sources=sources,
            fields=fields,
            evaluation=scope,
            values=values,
            design=design,
            inches=list(fig.get_size_inches()),
            dpi=self.dpi,
        )
        with Image.open(dest / f"{name}.png") as im:
            assert im.mode == "RGBA"
            assert all(
                im.getpixel(p)[3] == 0
                for p in [
                    (0, 0),
                    (im.width - 1, 0),
                    (0, im.height - 1),
                    (im.width - 1, im.height - 1),
                ]
            )
            assert abs(im.info["dpi"][0] - self.dpi) < 0.05
            assert all(
                abs(p - round(n * self.dpi)) <= 1
                for p, n in zip(im.size, record["inches"])
            )
        svg = (dest / f"{name}.svg").read_text()
        ET.fromstring(svg)
        assert {c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b", svg)} <= {
            c.lower() for c in PALETTE.values()
        }
        self.records.append(record)
        self.checks.append(dict(name=name, **check))
        plt.close(fig)


def contact_sheet(root, records, filename, columns=3):
    root = Path(root)
    cell = 1000
    pad = 28
    row_heights = [
        round(
            max(r["inches"][1] / r["inches"][0] for r in records[i : i + columns])
            * (cell - 2 * pad)
        )
        + 90
        for i in range(0, len(records), columns)
    ]
    sheet = Image.new("RGB", (columns * cell, sum(row_heights)), PAPER)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(font_manager.findfont("DejaVu Sans"), 19)
    top = 0
    for row, h in enumerate(row_heights):
        for col, r in enumerate(records[row * columns : (row + 1) * columns]):
            x = col * cell + pad
            draw.text(
                (x, top + 15), r["directory"] + " / " + r["name"], font=font, fill=INK
            )
            with Image.open(root / r["directory"] / (r["name"] + ".png")) as im:
                im.thumbnail((cell - 2 * pad, h - 85))
                sheet.paste(im, (x, top + 62), im)
        top += h
    sheet.save(root / filename, dpi=(150, 150))
