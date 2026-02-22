"""
Streamlit astronomy visualization app.

Single app with sidebar controls and two tabs:
  1. Sky View — planisphere for a ground-based observer
  2. Solar System — top-down heliocentric ecliptic view
"""

import datetime

import numpy as np
import streamlit as st
from astropy.coordinates import EarthLocation
from astropy.time import Time
import astropy.units as u

from astro.config import (
    DEFAULT_LAT, DEFAULT_LON, DEFAULT_ELEVATION,
    DEFAULT_MAG_LIMIT, PLANET_IDS, INNER_PLANETS,
)
from astro.data.constellations import load_constellation_lines
from astro.data.horizons import fetch_planet_radec
from astro.data.stars import fetch_stars
from astro.transforms.sky import build_altaz_frame, stars_to_altaz, constellation_segments_to_altaz, to_altaz
from astro.transforms.solar import fetch_heliocentric_positions
from astro.plot.sky_view import plot_sky
from astro.plot.solar_view import plot_solar_system


# ── Page config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Astronomy Visualizer",
    page_icon="🔭",
    layout="wide",
)

st.title("🔭 Astronomy Visualizer")
st.caption("Powered by astroquery · JPL Horizons · Hipparcos · d3-celestial")


# ── Sidebar controls ─────────────────────────────────────────────────────────

with st.sidebar:
    st.header("Observation Settings")

    # Date & time
    obs_date = st.date_input(
        "Date",
        value=datetime.date.today(),
    )
    obs_time = st.time_input(
        "Time (UTC)",
        value=datetime.time(22, 0),
        step=300,  # 5-minute steps
    )

    st.divider()

    # Observer location
    st.subheader("Observer Location")
    lat = st.number_input("Latitude (°N)", value=DEFAULT_LAT, min_value=-90.0, max_value=90.0, step=0.1, format="%.4f")
    lon = st.number_input("Longitude (°E)", value=DEFAULT_LON, min_value=-180.0, max_value=180.0, step=0.1, format="%.4f")
    elevation = st.number_input("Elevation (m)", value=DEFAULT_ELEVATION, min_value=0.0, max_value=8849.0, step=10.0)
    location_name = st.text_input("Location name", value="Cupertino, CA")

    st.divider()

    # Display options
    st.subheader("Display Options")
    mag_limit = st.slider(
        "Star magnitude limit",
        min_value=2.0, max_value=6.5, value=DEFAULT_MAG_LIMIT, step=0.5,
        help="Higher = more (fainter) stars shown",
    )
    planet_scope = st.radio(
        "Solar system scope",
        options=["All planets", "Inner solar system"],
        index=0,
        help="'Inner' zooms in to Mercury–Jupiter",
    )
    inner_only = planet_scope == "Inner solar system"

    planet_names = INNER_PLANETS if inner_only else list(PLANET_IDS.keys())


# ── Shared computation ────────────────────────────────────────────────────────

# Combine date + time into an astropy Time object
obs_datetime = datetime.datetime.combine(obs_date, obs_time)
obstime = Time(obs_datetime, scale="utc")
location = EarthLocation(lon=lon * u.deg, lat=lat * u.deg, height=elevation * u.m)


@st.cache_data(ttl=86400, show_spinner="Loading star catalog (Hipparcos)…")
def _fetch_stars(mag_limit: float):
    return fetch_stars(mag_limit=mag_limit)


@st.cache_data(ttl=3600, show_spinner="Fetching planet positions from JPL Horizons…")
def _fetch_planets(obstime_iso: str, lat: float, lon: float, elev: float, planets: tuple):
    t = Time(obstime_iso, scale="utc")
    loc = EarthLocation(lon=lon * u.deg, lat=lat * u.deg, height=elev * u.m)
    return fetch_planet_radec(t, loc, planet_names=list(planets))


@st.cache_data(ttl=3600, show_spinner="Loading constellation data…")
def _load_constellations():
    return load_constellation_lines()


# Fetch data (cached)
star_table = _fetch_stars(mag_limit)
planet_radec = _fetch_planets(
    obstime.isot, lat, lon, elevation, tuple(planet_names)
)
constellations = _load_constellations()


# ── Tabs ──────────────────────────────────────────────────────────────────────

tab_sky, tab_solar = st.tabs(["🌌 Sky View", "☀️ Solar System"])


# ── Tab 1: Sky View ───────────────────────────────────────────────────────────

with tab_sky:
    st.subheader(f"Sky View from {location_name}")
    st.caption(
        f"{obs_date.strftime('%B %d, %Y')} at {obs_time.strftime('%H:%M')} UTC  ·  "
        f"Lat {lat:.2f}°  Lon {lon:.2f}°  ·  Stars to mag {mag_limit}"
    )

    with st.spinner("Rendering sky view…"):
        altaz_frame = build_altaz_frame(obstime, location)

        # Stars → AltAz  (now returns bv and hip as well)
        stars_altaz, stars_vmag, stars_bv, stars_hip = stars_to_altaz(star_table, altaz_frame)

        # Planets → AltAz
        planet_altaz = {}
        for name, data in planet_radec.items():
            planet_altaz[name] = {
                "coord_altaz": to_altaz(data["coord"], altaz_frame),
                "mag": data["mag"],
            }

        # Constellation segments → AltAz
        const_segs_altaz = constellation_segments_to_altaz(constellations, altaz_frame)

        fig_sky = plot_sky(
            stars_altaz=stars_altaz,
            stars_vmag=stars_vmag,
            planet_data=planet_altaz,
            constellation_segs=const_segs_altaz,
            obstime=obstime,
            location_name=location_name,
            mag_limit=mag_limit,
            figsize=(9, 9),
            stars_bv=stars_bv,
            stars_hip=stars_hip,
        )

    st.pyplot(fig_sky, use_container_width=False)

    # Visible planets table
    visible_planets = [
        {
            "Planet": name.capitalize(),
            "Altitude": f"{planet_altaz[name]['coord_altaz'].alt.deg:.1f}°",
            "Azimuth": f"{planet_altaz[name]['coord_altaz'].az.deg:.1f}°",
            "Magnitude": f"{data['mag']:.1f}",
        }
        for name, data in planet_radec.items()
        if planet_altaz[name]["coord_altaz"].alt.deg > 0
    ]
    if visible_planets:
        st.markdown("**Visible planets above the horizon:**")
        st.table(visible_planets)
    else:
        st.info("No planets are above the horizon at this time and location.")


# ── Tab 2: Solar System ───────────────────────────────────────────────────────

with tab_solar:
    st.subheader("Solar System — Heliocentric Ecliptic View")
    st.caption(
        f"{obs_date.strftime('%B %d, %Y')}  ·  "
        f"{'Inner solar system' if inner_only else 'All planets'}  ·  "
        f"Viewed from above the ecliptic plane"
    )

    with st.spinner("Computing heliocentric positions…"):
        bodies = ["mercury", "venus", "earth", "mars", "jupiter"] if inner_only \
                 else ["mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune"]

        helio_positions = fetch_heliocentric_positions(obstime, bodies=bodies)

        fig_solar = plot_solar_system(
            positions=helio_positions,
            obstime=obstime,
            inner_only=inner_only,
            figsize=(10, 10),
        )

    st.pyplot(fig_solar, use_container_width=False)

    # Planet distances table
    st.markdown("**Planet distances from Sun:**")
    dist_rows = [
        {
            "Planet": body.capitalize(),
            "Distance (AU)": f"{data['dist_au']:.3f}",
            "Ecliptic Longitude": f"{data['lon_deg']:.1f}°",
            "Ecliptic Latitude": f"{data['lat_deg']:.2f}°",
        }
        for body, data in helio_positions.items()
    ]
    st.table(dist_rows)
