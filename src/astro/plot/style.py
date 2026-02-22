"""Shared visual style constants for astronomy plots."""

SKY_BG = "#080818"         # Near-black dark blue background
STAR_COLOR = "#e8e8ff"     # Slightly blue-white stars
HORIZON_COLOR = "#2a5a2a"  # Dark green horizon ring
GRID_COLOR = "#1a1a2a"     # Very dark grid lines
CONSTELLATION_COLOR = "#2a5a8a"  # Muted teal-blue constellation lines

PLANET_COLORS = {
    "mercury": "#b5b5b5",   # gray
    "venus":   "#e8c87a",   # pale gold
    "earth":   "#4fa3e0",   # blue
    "mars":    "#c1440e",   # rust red
    "jupiter": "#c88b3a",   # amber/tan
    "saturn":  "#e4d191",   # pale yellow
    "uranus":  "#7de8e8",   # cyan
    "neptune": "#4b70dd",   # blue
}

# Approximate angular diameter scaled to matplotlib marker area (points^2)
PLANET_MARKER_SIZES = {
    "mercury": 40,
    "venus":   80,
    "earth":   80,
    "mars":    60,
    "jupiter": 200,
    "saturn":  160,
    "uranus":  120,
    "neptune": 120,
}
