"""
Top-down heliocentric ecliptic view of the solar system.

Sun at origin. X axis points toward the vernal equinox (ecliptic longitude = 0°).
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from astropy.time import Time

from ..config import ORBITAL_ELEMENTS
from .style import SKY_BG, PLANET_COLORS, PLANET_MARKER_SIZES


# Inner planet scope: extent slightly beyond Jupiter
_INNER_EXTENT = 6.5   # AU
_OUTER_EXTENT = 32.0  # AU


def plot_solar_system(
    positions: dict,
    obstime: Time,
    inner_only: bool = False,
    figsize: tuple = (12, 12),
) -> plt.Figure:
    """
    Render top-down heliocentric ecliptic view.

    Parameters
    ----------
    positions : dict
        From transforms.solar.fetch_heliocentric_positions().
        Keys are body names; values are dicts with x, y, dist_au, lon_deg, lat_deg.
    obstime : Time
    inner_only : bool
        If True, zoom in to show only the inner solar system (out to ~Jupiter).
    figsize : tuple

    Returns
    -------
    matplotlib.figure.Figure
    """
    extent = _INNER_EXTENT if inner_only else _OUTER_EXTENT

    fig, ax = plt.subplots(figsize=figsize, facecolor=SKY_BG)
    ax.set_facecolor(SKY_BG)
    ax.set_aspect("equal")
    ax.set_xlim(-extent, extent)
    ax.set_ylim(-extent, extent)
    ax.set_xlabel("AU  (Ecliptic X →  Vernal Equinox)", color="#888899", fontsize=9)
    ax.set_ylabel("AU  (Ecliptic Y)", color="#888899", fontsize=9)
    ax.tick_params(colors="#666677", labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor("#222233")

    # ── Reference orbit ellipses ─────────────────────────────────────────────
    # Each orbit is a true Keplerian ellipse with the Sun at one focus.
    #
    # Parametric ellipse in the orbit's own frame (perihelion on +x axis):
    #   x' = a·cos(θ) - a·e          (shift so Sun/focus is at origin, not center)
    #   y' = a·√(1-e²)·sin(θ)        (semi-minor axis b = a·√(1-e²))
    #
    # Then rotate by the longitude of perihelion ω (measured from vernal equinox):
    #   x = x'·cos(ω) - y'·sin(ω)
    #   y = x'·sin(ω) + y'·cos(ω)
    #
    theta = np.linspace(0, 2 * np.pi, 1440)
    for planet, (a, e, om_deg) in ORBITAL_ELEMENTS.items():
        if inner_only and a > _INNER_EXTENT:
            continue
        b = a * np.sqrt(1 - e ** 2)       # semi-minor axis
        om = np.radians(om_deg)           # perihelion longitude in radians

        # Ellipse centered at (a·e, 0) in perihelion frame → shift so Sun is at origin
        xp = a * np.cos(theta) - a * e
        yp = b * np.sin(theta)

        # Rotate into ecliptic frame by longitude of perihelion
        x_orb = xp * np.cos(om) - yp * np.sin(om)
        y_orb = xp * np.sin(om) + yp * np.cos(om)

        ax.plot(
            x_orb, y_orb,
            color="#1e1e3a", linewidth=0.6, zorder=1, alpha=0.8,
        )

    # ── Sun ──────────────────────────────────────────────────────────────────
    sun = plt.Circle((0, 0), extent * 0.012, color="#FFD700", zorder=5)
    ax.add_patch(sun)
    # Glow effect
    sun_glow = plt.Circle((0, 0), extent * 0.022, color="#FFD70030", zorder=4)
    ax.add_patch(sun_glow)
    ax.text(0, extent * 0.035, "Sun", color="#FFD700",
            ha="center", va="bottom", fontsize=9, fontweight="bold")

    # ── Planets ──────────────────────────────────────────────────────────────
    for body, data in positions.items():
        x, y = data["x"], data["y"]
        dist = data["dist_au"]

        # Skip bodies outside the current view extent
        if abs(x) > extent * 1.05 or abs(y) > extent * 1.05:
            continue

        color = PLANET_COLORS.get(body, "white")
        size = PLANET_MARKER_SIZES.get(body, 60)

        ax.scatter([x], [y], s=size, c=[color], zorder=6,
                   edgecolors="white", linewidth=0.4)

        # Label: offset radially away from the Sun
        angle = np.arctan2(y, x)
        # Offset scales with distance so labels don't overlap the Sun region
        offset = max(dist * 0.13, extent * 0.025)
        lx = x + offset * np.cos(angle)
        ly = y + offset * np.sin(angle)

        ax.text(
            lx, ly, body.capitalize(),
            color="white", fontsize=8, ha="center", va="center",
            fontweight="bold",
        )
        ax.text(
            lx, ly - extent * 0.018,
            f"{dist:.2f} AU",
            color="#888899", fontsize=6, ha="center", va="center",
        )

    # ── Vernal equinox reference arrow ───────────────────────────────────────
    arrow_start = extent * 0.72
    arrow_end = extent * 0.88
    ax.annotate(
        "Vernal\nEquinox  ♈",
        xy=(arrow_end, 0),
        xytext=(arrow_start, 0),
        arrowprops=dict(arrowstyle="->", color="#666677", lw=1.0),
        color="#666677", fontsize=7, va="center",
    )

    # ── Title ────────────────────────────────────────────────────────────────
    view_label = "Inner Solar System" if inner_only else "Solar System"
    time_str = obstime.to_datetime().strftime("%Y-%m-%d")
    ax.set_title(
        f"{view_label} — Heliocentric Ecliptic View\n{time_str}",
        color="white", fontsize=14, pad=14,
    )

    fig.patch.set_facecolor(SKY_BG)
    plt.tight_layout()
    return fig
