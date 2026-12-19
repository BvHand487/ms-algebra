from __future__ import annotations

import math
from collections.abc import Callable
from itertools import pairwise

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection

from msalg import Number


# presents a Number as a (theta, radius) pair for polar plotting
def to_polar(num: Number) -> tuple[float, float]:
    delta = 2 * math.pi / num.algebra.rays
    return (delta * num.sign, float(num.mag))


# Assumes at least 1 point and all points are in the same algebra.
def star(
    points: list[Number],
    markers: bool = True,
    labels: bool = True,
    connect: bool = False,
):
    algebra = points[0].algebra
    angles = [ray * (2 * np.pi / algebra.rays) for ray in range(algebra.rays)]
    polars = list(map(to_polar, points))
    thetas, radii = zip(*polars)

    _, ax = plt.subplots(figsize=(5, 5), subplot_kw={"projection": "polar"})

    # Style
    ax.set_xticks(angles)
    ax.set_xticklabels([algebra.ray_name(i) for i in range(algebra.rays)], fontsize=10)
    ax.set_yticklabels([])
    ax.set_ylim(0, 1.15 * np.max(radii))
    ax.grid(True, linestyle="--", alpha=0.2)

    # Lines
    if connect and len(points) > 1:
        segments = []
        # segments = [np.array([start, end]) for start, end in pairwise(polars)] <- straight lines

        for (theta1, r1), (theta2, r2) in pairwise(polars):
            delta = (theta2 - theta1) % (2 * np.pi)
            theta = np.linspace(theta1, theta1 + delta, 16)
            radius = np.linspace(r1, r2, 16)
            segments.extend(
                np.array([start, end]) for start, end in pairwise(zip(theta, radius))
            )

        line = LineCollection(
            segments,
            linewidth=1,
        )
        line.set_array(np.linspace(0, 1, len(segments)))

        ax.add_collection(line)

    # Points
    if markers:
        ax.scatter(thetas, radii, s=10, zorder=1)

    # Point labels
    if labels:
        for point, (theta, radius) in zip(points, polars):
            ax.annotate(
                str(point),
                (theta, radius),
                xytext=(6, 6),
                textcoords="offset points",
                fontsize=8,
            )

    ax.set_title("Plot", pad=20, fontsize=12)
    plt.tight_layout()
    plt.show()


def scatter(
    points: list[Number],
    labels=False,
):
    star(points, markers=True, labels=labels)


def line(
    points: list[Number],
    markers=False,
    labels=False,
):
    star(points, markers=markers, labels=labels, connect=True)


def function(function: Callable, x: list[Number]):
    pass
