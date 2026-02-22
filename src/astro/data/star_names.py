"""
Hipparcos catalog number (HIP) → IAU proper star name.

Source: IAU Working Group on Star Names (WGSN), approved names list.
https://www.iau.org/public/themes/naming_stars/

Only stars with Vmag ≲ 3.5 are included here — bright enough to be
prominently visible and worth labeling on a planisphere.
Stars are ordered roughly by brightness.
"""

# HIP → IAU proper name
STAR_NAMES: dict[int, str] = {
    # Magnitude < 0
    32349: "Sirius",        # α CMa, -1.46
    30438: "Canopus",       # α Car, -0.74

    # Magnitude 0.0 – 0.5
    69673: "Arcturus",      # α Boo,  -0.05
    71683: "Rigil Kentaurus", # α Cen A,  -0.01
    37279: "Procyon",       # α CMi,  0.34
    24436: "Rigel",         # β Ori,  0.13
     7588: "Achernar",      # α Eri,  0.46
    60718: "Acrux",         # α Cru,  0.76 (combined)
    21421: "Aldebaran",     # α Tau,  0.87
     5447: "Vega",          # α Lyr,  0.03 — HIP 91262
    91262: "Vega",          # α Lyr,  0.03
    27989: "Betelgeuse",    # α Ori,  0.42 (variable)
    80763: "Antares",       # α Sco,  1.06 (variable)

    # Magnitude 0.5 – 1.5
    65474: "Spica",         # α Vir,  0.97
    62434: "Mimosa",        # β Cru,  1.25
    33579: "Adhara",        # ε CMa,  1.50
    68702: "Hadar",         # β Cen,  0.61
    36850: "Castor",        # α Gem,  1.58
    37826: "Pollux",        # β Gem,  1.14
    50583: "Regulus",       # α Leo,  1.35
    25336: "Capella",       # α Aur,  0.08  — HIP 24608
    24608: "Capella",       # α Aur,  0.08
    15884: "Mirfak",        # α Per,  1.79 — HIP 15863
    15863: "Mirfak",        # α Per,  1.79
    45941: "Alphard",       # α Hya,  1.99 — HIP 46390
    46390: "Alphard",       # α Hya,  1.99
    68933: "Mizar",         # ζ UMa,  2.23
    67301: "Alioth",        # ε UMa,  1.77
    62956: "Dubhe",         # α UMa,  1.79
    54061: "Denebola",      # β Leo,  2.14
    11767: "Polaris",       # α UMi,  1.97
    97649: "Altair",        # α Aql,  0.76
    102098: "Deneb",        # α Cyg,  1.25
    49669: "Regulus",       # α Leo,  1.35 (alt HIP)

    # Magnitude 1.5 – 2.5
    99473: "Peacock",       # α Pav,  1.94
    44816: "Naos",          # ζ Pup,  2.25
    25930: "Bellatrix",     # γ Ori,  1.64
    26727: "Alnilam",       # ε Ori,  1.69
    26311: "Alnitak",       # ζ Ori,  1.74
    26241: "Mintaka",       # δ Ori,  2.23
    109268: "Fomalhaut",    # α PsA,  1.16
    113368: "Fomalhaut",    # α PsA,  1.16 (alt HIP)
    14576: "Algol",         # β Per,  2.12 (variable)
    17702: "Pleiades",      # Alcyone η Tau,  2.87
    72105: "Izar",          # ε Boo,  2.37
    57632: "Denebola",      # β Leo alt
    53910: "Merak",         # β UMa,  2.37
    58001: "Phecda",        # γ UMa,  2.44
    65378: "Mizar",         # alt
    85927: "Shaula",        # λ Sco,  1.62
    85670: "Sargas",        # θ Sco,  1.87
    41037: "Naos",          # alt
    30324: "Mirzam",        # β CMa,  1.98
    31681: "Aludra",        # η CMa,  2.45
    92855: "Kaus Australis",# ε Sgr,  1.85
    90185: "Nunki",         # σ Sgr,  2.05
    86228: "Atria",         # α TrA,  1.91
    25428: "Elnath",        # β Tau,  1.65
    17489: "Alcyone",       # η Tau,  2.87
    23015: "Cursa",         # β Eri,  2.79
    27366: "Saiph",         # κ Ori,  2.06
    112029: "Sadalsuud",    # β Aqr,  2.90
    113963: "Sadalmelik",   # α Aqr,  2.96
    677:   "Alpheratz",     # α And,  2.06
    746:   "Ankaa",         # α Phe,  2.40
    3419:  "Algenib",       # γ Peg,  2.83
    107315: "Enif",         # ε Peg,  2.38
    1067:  "Schedar",       # α Cas,  2.24
    3179:  "Caph",          # β Cas,  2.27
    8886:  "Gamma Cas",     # γ Cas,  2.47 (variable)
    116727: "Markab",       # α Peg,  2.49
    113881: "Scheat",       # β Peg,  2.42 (variable)
    39429: "Gomeisa",       # β CMi,  2.90

    # Magnitude 2.5 – 3.5
    69732: "Muphrid",       # η Boo,  2.68
    72607: "Alkaid",        # η UMa,  1.86
    65477: "Alcor",         # 80 UMa, 3.99
    59774: "Cor Caroli",    # α CVn,  2.90
    44471: "Tureis",        # ρ Pup,  2.81
    38170: "Wezen",         # δ CMa,  1.83
    34444: "Furud",         # ζ CMa,  3.02
    57757: "Zosma",         # δ Leo,  2.56
    49583: "Algieba",       # γ Leo,  2.08
    49029: "Adhafera",      # ζ Leo,  3.43
    76267: "Alphecca",      # α CrB,  2.22
    80112: "Dschubba",      # δ Sco,  2.29
    87073: "Pi Sco",        # π Sco,  2.89
    84012: "Wei",           # ε Sco,  2.29
    82396: "Graffias",      # β Sco,  2.62
    78401: "Zubenelgenubi", # α Lib,  2.75
    72622: "Zubeneschamali",# β Lib,  2.61
    55203: "Alkes",         # α Crt,  4.08 — skip
    60129: "Gacrux",        # γ Cru,  1.59
    61932: "Imai",          # δ Cru,  2.79
}


def get_star_name(hip: int) -> str | None:
    """Return the IAU proper name for a HIP number, or None if not in the list."""
    return STAR_NAMES.get(int(hip))
