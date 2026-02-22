"""Default configuration for the astronomy visualization app."""

# Observer defaults: Cupertino, CA
DEFAULT_LAT = 37.3230
DEFAULT_LON = -122.0322
DEFAULT_ELEVATION = 50.0  # meters

DEFAULT_MAG_LIMIT = 5.0  # visual magnitude limit for star display

# JPL Horizons major body IDs
PLANET_IDS = {
    "mercury": "199",
    "venus": "299",
    "mars": "499",
    "jupiter": "599",
    "saturn": "699",
    "uranus": "799",
    "neptune": "899",
}

# Planets shown in "inner solar system" mode
INNER_PLANETS = ["mercury", "venus", "mars", "jupiter"]

# All planets
ALL_PLANETS = list(PLANET_IDS.keys())

# Mean orbital elements for reference orbit ellipses (J2000 epoch, ecliptic plane)
#   a  = semi-major axis (AU)
#   e  = eccentricity
#   om = longitude of perihelion (degrees) — rotates the ellipse in the ecliptic plane
#        so the Sun sits at the correct focus, not just at the geometric center.
# Sources: NASA Jet Propulsion Laboratory planetary fact sheets / Meeus "Astronomical Algorithms"
ORBITAL_ELEMENTS = {
    #            a        e       om (°)
    "mercury": (0.38710, 0.20563,  77.45),
    "venus":   (0.72333, 0.00677, 131.53),
    "earth":   (1.00000, 0.01671, 102.94),
    "mars":    (1.52366, 0.09341, 336.04),
    "jupiter": (5.20336, 0.04839,  14.75),
    "saturn":  (9.53707, 0.05415,  92.43),
    "uranus":  (19.1913, 0.04717, 170.96),
    "neptune": (30.0690, 0.00859,  44.97),
}
