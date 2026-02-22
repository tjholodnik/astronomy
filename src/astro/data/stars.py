"""Fetch naked-eye star catalog from VizieR (Hipparcos I/239/hip_main)."""

from astropy.table import Table


def fetch_stars(mag_limit: float = 6.5) -> Table:
    """
    Fetch naked-eye stars from the Hipparcos catalog via VizieR.

    Parameters
    ----------
    mag_limit : float
        Faint magnitude cutoff (V band). Default 6.5 yields ~9,000 stars.

    Returns
    -------
    astropy.table.Table
        Table with columns: HIP, RAICRS, DEICRS, Vmag, B-V
        B-V is the Johnson B minus V color index:
          negative (blue) → hot blue-white star
          ~0              → white star (A-type)
          ~0.6            → yellow star (G-type, like the Sun)
          ~1.5            → red/orange giant (K/M-type)
    """
    from astroquery.vizier import Vizier

    v = Vizier(
        columns=["HIP", "RAICRS", "DEICRS", "Vmag", "B-V"],
        column_filters={"Vmag": f"<{mag_limit}"},
        row_limit=-1,
    )
    result = v.query_constraints(catalog="I/239/hip_main")
    return result[0]
