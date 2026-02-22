"""Barycentric → HeliocentricTrueEcliptic transform for top-down solar system view."""

import numpy as np
from astropy.coordinates import (
    ICRS,
    HeliocentricTrueEcliptic,
    SkyCoord,
    get_body_barycentric,
    solar_system_ephemeris,
)
from astropy.time import Time
import astropy.units as u


# Bodies to include (always includes earth for reference; sun derived as origin)
_ALL_BODIES = ["mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune"]


def fetch_heliocentric_positions(
    obstime: Time,
    bodies: list[str] | None = None,
    ephemeris: str = "builtin",
) -> dict:
    """
    Compute heliocentric ecliptic positions of solar system bodies.

    Uses astropy's built-in ephemeris (offline, instant). Accuracy is sufficient
    for AU-scale visualization (~71 arcsec error for outer planets).

    Parameters
    ----------
    obstime : Time
        Observation time.
    bodies : list of str, optional
        Body names (astropy-recognized). Defaults to all 8 planets.
    ephemeris : str
        Ephemeris to use ('builtin', 'de432s', etc.).

    Returns
    -------
    dict
        Mapping of body name ->
            {'x': float (AU), 'y': float (AU),
             'lon_deg': float, 'lat_deg': float, 'dist_au': float}
        All positions are in the heliocentric ecliptic plane (2D projection).
    """
    if bodies is None:
        bodies = _ALL_BODIES

    positions = {}
    with solar_system_ephemeris.set(ephemeris):
        for body in bodies:
            bary_cart = get_body_barycentric(body, obstime)
            sc = SkyCoord(bary_cart, frame=ICRS(), obstime=obstime)
            ecl = sc.transform_to(
                HeliocentricTrueEcliptic(equinox="J2000", obstime=obstime)
            )
            lon_rad = ecl.lon.rad
            dist_au = ecl.distance.to(u.AU).value
            positions[body] = {
                "x": dist_au * np.cos(lon_rad),
                "y": dist_au * np.sin(lon_rad),
                "lon_deg": ecl.lon.deg,
                "lat_deg": ecl.lat.deg,
                "dist_au": dist_au,
            }

    return positions
