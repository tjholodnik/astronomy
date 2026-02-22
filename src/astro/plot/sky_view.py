"""
Planisphere-style full-hemisphere sky view.

Polar projection: North at top, azimuth increases clockwise.
Zenith at center (r=0), horizon at rim (r=90 degrees coaltitude).
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from astropy.coordinates import SkyCoord
from astropy.time import Time

from .style import SKY_BG, HORIZON_COLOR, CONSTELLATION_COLOR, PLANET_COLORS
from ..data.star_names import get_star_name


# ── Magnitude → marker size ───────────────────────────────────────────────────
#
# The magnitude scale is logarithmic: 1 mag step = 2.512× in brightness.
# We map to marker *area* with an exponential so the visual contrast matches:
#   size(m) = SIZE_FAINT × 10^( k × (mag_limit − m) )
#
def _mag_to_size(vmag: np.ndarray, mag_limit: float) -> np.ndarray:
    """
    Map V magnitudes to scatter marker areas (pt²) via exponential curve.
    mag 1 → ~180 pt²  |  mag 6 → ~1 pt²
    """
    SIZE_BRIGHT = 180.0
    SIZE_FAINT  = 1.0
    MAG_BRIGHT  = 1.0
    mag_range = max(mag_limit - MAG_BRIGHT, 1.0)
    k = np.log10(SIZE_BRIGHT / SIZE_FAINT) / mag_range
    sizes = SIZE_FAINT * 10.0 ** (k * (mag_limit - vmag))
    return np.clip(sizes, SIZE_FAINT, SIZE_BRIGHT * 4)


# ── B-V color index → RGB hex ─────────────────────────────────────────────────
#
# The Johnson B-V index measures a star's colour temperature:
#   B-V < 0        → hot blue-white (O/B type, e.g. Rigel)
#   B-V ≈ 0        → white (A type, e.g. Sirius, Vega)
#   B-V ≈ 0.5–0.7  → yellow (G type, like our Sun)
#   B-V ≈ 1.0–1.5  → orange-red (K/M type, e.g. Arcturus, Betelgeuse)
#
# We linearly interpolate across a 5-stop palette tuned for a dark background.
#
_BV_STOPS = [
    (-0.35, "#9bb4ff"),   # hot blue-white  (O/B)
    ( 0.00, "#cad7ff"),   # blue-white       (A)
    ( 0.30, "#f0f0ff"),   # white            (F)
    ( 0.65, "#ffffa0"),   # yellow           (G)
    ( 1.00, "#ffcc6f"),   # orange           (K)
    ( 1.60, "#ff7733"),   # red-orange       (M)
]
_BV_VALS   = np.array([s[0] for s in _BV_STOPS])
_BV_COLORS = np.array([
    [int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)]
    for _, c in _BV_STOPS
], dtype=float)


def _bv_to_rgba(bv: np.ndarray, alpha: float = 0.92) -> np.ndarray:
    """
    Convert an array of B-V values to RGBA colours via the palette above.
    NaN values (missing B-V) fall back to the white (A-type) colour.
    Returns shape (N, 4) array of floats in [0, 1].
    """
    bv_clean = np.where(np.isnan(bv), 0.30, bv)   # default: white (F-type)
    bv_clip  = np.clip(bv_clean, _BV_VALS[0], _BV_VALS[-1])

    # Vectorised linear interpolation across the colour stops
    rgb = np.zeros((len(bv_clip), 3))
    for ch in range(3):
        rgb[:, ch] = np.interp(bv_clip, _BV_VALS, _BV_COLORS[:, ch])

    rgba = np.ones((len(bv_clip), 4))
    rgba[:, :3] = rgb / 255.0
    rgba[:,  3] = alpha
    return rgba


def plot_sky(
    stars_altaz: SkyCoord,
    stars_vmag: np.ndarray,
    planet_data: dict,
    constellation_segs: list,
    obstime: Time,
    location_name: str = "Observer",
    mag_limit: float = 6.5,
    figsize: tuple = (10, 10),
    stars_bv: np.ndarray | None = None,
    stars_hip: np.ndarray | None = None,
    star_name_mag_limit: float = 2.5,
) -> plt.Figure:
    """
    Render a full-hemisphere planisphere.

    Parameters
    ----------
    stars_altaz : SkyCoord (array, AltAz frame)
    stars_vmag  : np.ndarray — V magnitudes
    planet_data : dict — name -> {'coord_altaz': SkyCoord, 'mag': float}
    constellation_segs : list of (altaz_a, altaz_b, constellation_full_name)
    obstime : Time
    location_name : str
    mag_limit : float — faint cutoff for star display
    figsize : tuple
    stars_bv  : np.ndarray | None — B-V colour indices (same order as stars_altaz).
                If None, all stars rendered in default white.
    stars_hip : np.ndarray | None — HIP catalog numbers for star name lookup.
                If None, no star names are shown.
    star_name_mag_limit : float — only label stars brighter than this magnitude.
                Default 2.5 labels the ~40 most prominent named stars visible.

    Returns
    -------
    matplotlib.figure.Figure
    """
    fig = plt.figure(figsize=figsize, facecolor=SKY_BG)
    ax  = fig.add_subplot(111, projection="polar", facecolor=SKY_BG)

    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)        # clockwise azimuth
    ax.set_rlim(0, 92)

    ax.set_rticks([30, 60, 90])
    ax.set_yticklabels(["60°", "30°", "0°"], color="#444466", size=7)
    ax.tick_params(axis="x", colors="#444466", labelsize=7)
    ax.grid(color="#111128", linewidth=0.4, linestyle="--", alpha=0.5)

    # ── Stars ─────────────────────────────────────────────────────────────────
    visible = (stars_altaz.alt.deg > 0) & (stars_vmag <= mag_limit)
    az_rad  = stars_altaz.az.rad[visible]
    coalt   = 90.0 - stars_altaz.alt.deg[visible]
    vmag    = stars_vmag[visible]
    bv      = stars_bv[visible]  if stars_bv  is not None else np.full(visible.sum(), np.nan)
    hip     = stars_hip[visible] if stars_hip is not None else np.zeros(visible.sum(), dtype=int)

    # Sort faint → bright so brighter markers render on top
    order  = np.argsort(vmag)[::-1]
    az_rad, coalt, vmag, bv, hip = (a[order] for a in (az_rad, coalt, vmag, bv, hip))

    sizes  = _mag_to_size(vmag, mag_limit)
    colors = _bv_to_rgba(bv, alpha=0.92)

    # Soft glow halo for stars brighter than mag 2
    bright = vmag < 2.0
    if bright.any():
        glow_colors = _bv_to_rgba(bv[bright], alpha=0.08)
        ax.scatter(az_rad[bright], coalt[bright],
                   s=sizes[bright] * 3, c=glow_colors,
                   linewidths=0, zorder=3)

    ax.scatter(az_rad, coalt, s=sizes, c=colors, linewidths=0, zorder=4)

    # ── Named star labels ─────────────────────────────────────────────────────
    # Show IAU proper names for bright stars (mag < star_name_mag_limit).
    # Labels are offset slightly from the marker and stroked for legibility.
    if stars_hip is not None:
        named_mask = vmag <= star_name_mag_limit
        for i in np.where(named_mask)[0]:
            name = get_star_name(int(hip[i]))
            if name is None:
                continue
            ax.annotate(
                name,
                (az_rad[i], coalt[i]),
                textcoords="offset points",
                xytext=(7, 5),
                color="#ffe8a0",          # warm yellow-white — distinct from const labels
                fontsize=6.5,
                fontstyle="italic",
                path_effects=[pe.withStroke(linewidth=2.2, foreground=SKY_BG)],
                zorder=7,
            )

    # ── Constellation lines ───────────────────────────────────────────────────
    const_midpoints: dict[str, list] = {}

    for entry in constellation_segs:
        if len(entry) == 3:
            seg_a, seg_b, const_name = entry
        else:
            seg_a, seg_b = entry
            const_name = None

        alt_a, alt_b = seg_a.alt.deg, seg_b.alt.deg
        if alt_a < -5 and alt_b < -5:
            continue

        az_a = seg_a.az.rad
        az_b = seg_b.az.rad
        r_a  = np.clip(90.0 - alt_a, 0, 92)
        r_b  = np.clip(90.0 - alt_b, 0, 92)

        # Fix azimuth wrap-around at the 0/2π boundary
        delta = az_b - az_a
        if delta > np.pi:
            az_b -= 2 * np.pi
        elif delta < -np.pi:
            az_b += 2 * np.pi

        ax.plot(
            [az_a, az_b], [r_a, r_b],
            color=CONSTELLATION_COLOR, linewidth=1.1, alpha=0.85,
            solid_capstyle="round", zorder=5,
        )

        if const_name:
            az_mid = (az_a + az_b) / 2
            r_mid  = (r_a  + r_b)  / 2
            if r_mid <= 90:
                const_midpoints.setdefault(const_name, []).append((az_mid, r_mid))

    # ── Constellation full-name labels ────────────────────────────────────────
    for const_name, pts in const_midpoints.items():
        if not pts:
            continue
        az_c = np.mean([p[0] for p in pts])
        r_c  = np.mean([p[1] for p in pts])
        if r_c > 88:
            continue
        ax.text(
            az_c, r_c, const_name,
            ha="center", va="center",
            color="#9ecfee", fontsize=7.0, fontstyle="italic", alpha=0.90,
            path_effects=[pe.withStroke(linewidth=2.5, foreground=SKY_BG)],
            zorder=6,
        )

    # ── Planets ───────────────────────────────────────────────────────────────
    for name, data in planet_data.items():
        coord = data["coord_altaz"]
        if coord.alt.deg < -1:
            continue
        az_p  = coord.az.rad
        r_p   = 90.0 - coord.alt.deg
        color = PLANET_COLORS.get(name, "yellow")
        ax.scatter([az_p], [r_p], s=500, c=[color], alpha=0.12,
                   linewidths=0, zorder=8)
        ax.scatter([az_p], [r_p], s=160, c=[color], zorder=9,
                   edgecolors="white", linewidth=0.7)
        ax.annotate(
            name.capitalize(),
            (az_p, r_p),
            textcoords="offset points",
            xytext=(10, 4),
            color=color,
            fontsize=8.5,
            fontweight="bold",
            path_effects=[pe.withStroke(linewidth=2.0, foreground=SKY_BG)],
            zorder=10,
        )

    # ── Horizon ring ──────────────────────────────────────────────────────────
    theta = np.linspace(0, 2 * np.pi, 361)
    ax.plot(theta, np.full(361, 90.0), color=HORIZON_COLOR,
            linewidth=2.0, zorder=11)

    # ── Cardinal direction labels ─────────────────────────────────────────────
    for az_deg, label in [(0, "N"), (90, "E"), (180, "S"), (270, "W")]:
        ax.text(
            np.radians(az_deg), 96, label,
            ha="center", va="center",
            color="white", fontsize=13, fontweight="bold",
            path_effects=[pe.withStroke(linewidth=2.5, foreground=SKY_BG)],
        )

    # ── Magnitude + colour legend ─────────────────────────────────────────────
    legend_mags   = [1, 2, 3, 4, 5]
    legend_sizes  = _mag_to_size(np.array(legend_mags, dtype=float), mag_limit)
    # Representative B-V values for the legend colour swatches
    legend_bv     = np.array([-0.2, 0.0, 0.3, 0.8, 1.3])
    legend_colors = _bv_to_rgba(legend_bv, alpha=0.92)
    legend_handles = [
        plt.scatter([], [], s=s, c=[c], label=f"mag {m}")
        for s, c, m in zip(legend_sizes, legend_colors, legend_mags)
    ]
    leg = ax.legend(
        handles=legend_handles,
        title="Magnitude",
        loc="lower left",
        bbox_to_anchor=(0.02, 0.02),
        framealpha=0.3,
        facecolor="#0a0a20",
        edgecolor="#333355",
        labelcolor="white",
        title_fontsize=7,
        fontsize=7,
        scatterpoints=1,
        handletextpad=0.6,
    )
    leg.get_title().set_color("white")

    # ── Title ─────────────────────────────────────────────────────────────────
    time_str = obstime.to_datetime().strftime("%Y-%m-%d %H:%M UTC")
    ax.set_title(
        f"Sky View — {location_name}\n{time_str}",
        color="white", pad=20, fontsize=13,
    )

    fig.patch.set_facecolor(SKY_BG)
    plt.tight_layout()
    return fig
