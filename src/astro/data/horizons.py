"""Fetch planet positions from JPL Horizons via astroquery."""

from astropy.coordinates import SkyCoord
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u

from ..config import PLANET_IDS


def fetch_planet_radec(
    obstime: Time,
    location: EarthLocation,
    planet_names: list[str] | None = None,
) -> dict:
    """
    Fetch apparent RA/Dec and visual magnitude for planets from JPL Horizons.

    Parameters
    ----------
    obstime : Time
        Observation time (UTC).
    location : EarthLocation
        Observer location on Earth.
    planet_names : list of str, optional
        Subset of planet names to fetch. Defaults to all planets in PLANET_IDS.

    Returns
    -------
    dict
        Mapping of planet name -> {'coord': SkyCoord (ICRS), 'mag': float}
    """
    from astroquery.jplhorizons import Horizons

    if planet_names is None:
        planet_names = list(PLANET_IDS.keys())

    # Horizons location dict — lon must be east-positive
    loc = {
        "lon": location.lon.deg,
        "lat": location.lat.deg,
        "elevation": location.height.to(u.km).value,
    }

    results = {}
    for name in planet_names:
        body_id = PLANET_IDS[name]
        obj = Horizons(
            id=body_id,
            location=loc,
            epochs=obstime.jd,
            id_type="id",
        )
        # quantities: 1=RA/Dec, 9=visual magnitude
        eph = obj.ephemerides(quantities="1,9", closest_apparition=False)
        ra = eph["RA"][0] * u.deg
        dec = eph["DEC"][0] * u.deg
        mag = float(eph["V"][0])
        results[name] = {
            "coord": SkyCoord(ra=ra, dec=dec, frame="icrs"),
            "mag": mag,
        }

    return results
