"""Load bundled IAU constellation stick-figure line data."""

import json
from pathlib import Path

from astropy.coordinates import SkyCoord
import astropy.units as u

from .constellation_names import full_name

# Bundled data file (ICRS J2000 coordinates, GeoJSON format from d3-celestial)
_DATA_FILE = Path(__file__).parent.parent.parent.parent / "data" / "constellation_lines.json"


def load_constellation_lines() -> list[dict]:
    """
    Load constellation line segments from the bundled GeoJSON file.

    Returns
    -------
    list of dict
        Each dict has:
            'name' : str  — full IAU constellation name (e.g. "Orion", "Ursa Major")
            'abbr' : str  — IAU 3-letter abbreviation (e.g. "Ori", "UMa")
            'segments' : list of (SkyCoord, SkyCoord) — line endpoint pairs in ICRS
    """
    with open(_DATA_FILE) as f:
        geojson = json.load(f)

    constellations = []
    for feature in geojson["features"]:
        abbr = feature["id"]
        # Resolve abbreviation to full IAU name; fall back to abbr if unknown
        name = full_name(abbr)
        geom = feature["geometry"]

        segments = []
        # geometry is MultiLineString: list of linestrings, each a list of [ra, dec] pairs
        for linestring in geom["coordinates"]:
            for i in range(len(linestring) - 1):
                ra0, dec0 = linestring[i]
                ra1, dec1 = linestring[i + 1]
                a = SkyCoord(ra=ra0 * u.deg, dec=dec0 * u.deg, frame="icrs")
                b = SkyCoord(ra=ra1 * u.deg, dec=dec1 * u.deg, frame="icrs")
                segments.append((a, b))

        constellations.append({"name": name, "abbr": abbr, "segments": segments})

    return constellations
