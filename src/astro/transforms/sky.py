"""ICRS → AltAz coordinate transform for ground-based sky view."""

import numpy as np
from astropy.coordinates import AltAz, EarthLocation, SkyCoord
from astropy.time import Time
import astropy.units as u


def build_altaz_frame(obstime: Time, location: EarthLocation) -> AltAz:
    """
    Construct an AltAz reference frame for a given observer and time.

    The transform automatically applies precession/nutation, Earth rotation,
    topocentric parallax, and optionally atmospheric refraction.
    """
    return AltAz(obstime=obstime, location=location)


def to_altaz(skycoord: SkyCoord, frame: AltAz) -> SkyCoord:
    """Transform an ICRS SkyCoord (scalar or array) to AltAz."""
    return skycoord.transform_to(frame)


def stars_to_altaz(star_table, frame: AltAz) -> tuple:
    """
    Vectorized transform of the Hipparcos star table to AltAz.

    Parameters
    ----------
    star_table : astropy Table
        Must have columns RAICRS, DEICRS, Vmag, B-V, HIP
        (as returned by VizieR I/239/hip_main).
    frame : AltAz

    Returns
    -------
    altaz : SkyCoord in AltAz (array)
    vmag  : np.ndarray of V magnitudes, same order
    bv    : np.ndarray of B-V color indices, same order (NaN where missing)
    hip   : np.ndarray of HIP catalog numbers (int), same order
    """
    ra  = np.array(star_table["RAICRS"])
    dec = np.array(star_table["DEICRS"])
    vmag = np.array(star_table["Vmag"], dtype=float)
    bv   = np.array(star_table["B-V"],  dtype=float)   # may contain NaN
    hip  = np.array(star_table["HIP"],  dtype=int)

    icrs  = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame="icrs")
    altaz = icrs.transform_to(frame)
    return altaz, vmag, bv, hip


def constellation_segments_to_altaz(constellations: list, frame: AltAz) -> list:
    """
    Transform all constellation line segment endpoints to AltAz.

    Parameters
    ----------
    constellations : list of dicts from data.constellations.load_constellation_lines()
    frame : AltAz

    Returns
    -------
    list of (SkyCoord_a_altaz, SkyCoord_b_altaz, constellation_name) 3-tuples
        The constellation name is included so the plotter can label each pattern.
    """
    transformed = []
    for const in constellations:
        name = const["name"]
        for seg_a, seg_b in const["segments"]:
            a_altaz = seg_a.transform_to(frame)
            b_altaz = seg_b.transform_to(frame)
            transformed.append((a_altaz, b_altaz, name))
    return transformed
