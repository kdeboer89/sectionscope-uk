"""Clean-room UK four-nation statutory highway, street-security, and planning-obligation rules.

All statutory citations derive directly from published UK primary and secondary legislation
under Crown Copyright / Open Government Licence v3.0 (legislation.gov.uk).
"""

from __future__ import annotations

from typing import Any

# Inner London Boroughs + City of London where Part XI of the Highways Act 1980
# (including the Advance Payments Code, ss.219-225) does NOT apply per s.204(1).
INNER_LONDON_ONS_CODES: frozenset[str] = frozenset({
    "E09000001",  # City of London
    "E09000007",  # Camden
    "E09000011",  # Greenwich (former LCC metropolitan borough area)
    "E09000012",  # Hackney
    "E09000013",  # Hammersmith and Fulham
    "E09000019",  # Islington
    "E09000020",  # Kensington and Chelsea
    "E09000022",  # Lambeth
    "E09000023",  # Lewisham
    "E09000028",  # Southwark
    "E09000030",  # Tower Hamlets
    "E09000032",  # Wandsworth
    "E09000033",  # Westminster
})

# Devolved UK Local Planning / Roads Authorities outside MHCLG's England-only CSV
# (ONS standard codes under Open Government Licence v3.0)
DEVOLVED_AUTHORITIES: list[dict[str, str]] = [
    # Wales (22 Unitary Authorities — both LPA and Highway Authority)
    {"ons_code": "W06000001", "name": "Isle of Anglesey County Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000002", "name": "Gwynedd Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000003", "name": "Conwy County Borough Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000004", "name": "Denbighshire County Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000005", "name": "Flintshire County Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000006", "name": "Wrexham County Borough Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000008", "name": "Ceredigion County Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000009", "name": "Pembrokeshire County Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000010", "name": "Carmarthenshire County Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000011", "name": "Swansea Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000012", "name": "Neath Port Talbot Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000013", "name": "Bridgend County Borough Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000014", "name": "Vale of Glamorgan Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000015", "name": "Cardiff Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000016", "name": "Rhondda Cynon Taf County Borough Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000018", "name": "Caerphilly County Borough Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000019", "name": "Blaenau Gwent County Borough Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000020", "name": "Torfaen County Borough Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000021", "name": "Monmouthshire County Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000022", "name": "Newport City Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000023", "name": "Powys County Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    {"ons_code": "W06000024", "name": "Merthyr Tydfil County Borough Council", "nation": "Wales", "region": "Wales", "la_type": "WUA"},
    # Scotland (32 Council Areas — both Planning Authority and Local Roads Authority)
    {"ons_code": "S12000005", "name": "Clackmannanshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000006", "name": "Dumfries and Galloway Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000008", "name": "East Ayrshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000010", "name": "East Lothian Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000011", "name": "East Renfrewshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000013", "name": "Comhairle nan Eilean Siar", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000014", "name": "Falkirk Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000017", "name": "Highland Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000018", "name": "Inverclyde Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000019", "name": "Midlothian Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000020", "name": "Moray Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000021", "name": "North Ayrshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000023", "name": "Orkney Islands Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000026", "name": "Scottish Borders Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000027", "name": "Shetland Islands Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000028", "name": "South Ayrshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000029", "name": "South Lanarkshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000030", "name": "Stirling Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000033", "name": "Aberdeen City Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000034", "name": "Aberdeenshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000035", "name": "Argyll and Bute Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000036", "name": "City of Edinburgh Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000038", "name": "Renfrewshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000039", "name": "West Dunbartonshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000040", "name": "West Lothian Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000041", "name": "Angus Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000042", "name": "Dundee City Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000045", "name": "East Dunbartonshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000047", "name": "Fife Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000048", "name": "Perth and Kinross Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000049", "name": "Glasgow City Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    {"ons_code": "S12000050", "name": "North Lanarkshire Council", "nation": "Scotland", "region": "Scotland", "la_type": "SCO"},
    # Northern Ireland (11 Local Planning Authorities; Roads administered centrally by DfI Roads)
    {"ons_code": "N09000001", "name": "Antrim and Newtownabbey Borough Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
    {"ons_code": "N09000002", "name": "Armagh City, Banbridge and Craigavon Borough Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
    {"ons_code": "N09000003", "name": "Belfast City Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
    {"ons_code": "N09000004", "name": "Causeway Coast and Glens Borough Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
    {"ons_code": "N09000005", "name": "Derry City and Strabane District Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
    {"ons_code": "N09000006", "name": "Fermanagh and Omagh District Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
    {"ons_code": "N09000007", "name": "Lisburn and Castlereagh City Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
    {"ons_code": "N09000008", "name": "Mid and East Antrim Borough Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
    {"ons_code": "N09000009", "name": "Mid Ulster District Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
    {"ons_code": "N09000010", "name": "Newry, Mourne and Down District Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
    {"ons_code": "N09000011", "name": "Ards and North Down Borough Council", "nation": "Northern Ireland", "region": "Northern Ireland", "la_type": "NID"},
]

# Regional Q3 2026 base residential build cost benchmarks (£/m² GIA, ONS OPI Q3 2026 indexed)
REGIONAL_BUILD_COST_M2: dict[str, int] = {
    "London": 3120,
    "South East": 2290,
    "East of England": 2160,
    "South West": 2110,
    "West Midlands": 1960,
    "East Midlands": 1920,
    "North West": 1950,
    "Yorkshire and The Humber": 1890,
    "North East": 1840,
    "Wales": 1910,
    "Scotland": 2040,
    "Northern Ireland": 1820,
}


def resolve_statutory_regime(ons_code: str, la_type: str, nation: str = "England") -> dict[str, Any]:
    """Return the exact statutory highway security, adoption, obligation & BNG regime."""
    code = (ons_code or "").strip()

    if nation == "Scotland" or code.startswith("S"):
        return {
            "nation": "Scotland",
            "apc_applies": True,
            "security_regime_name": "Scottish Road Construction Consent & Road Bond",
            "street_security_statute": "Roads (Scotland) Act 1984, ss.17 & 21; Security for Private Road Works (Scotland) Regulations 1985",
            "adoption_instrument": "Roads (Scotland) Act 1984 s.16 / s.21 Road Construction Consent (RCC)",
            "offsite_works_instrument": "Roads (Scotland) Act 1984 s.48 / s.56 Agreement",
            "planning_obligation_instrument": "Town and Country Planning (Scotland) Act 1997 s.75 Planning Obligation",
            "bng_regime": "NPF4 Policy 3 Biodiversity Enhancement (Scotland — England 10% Sch. 7A metric does not apply)",
            "bng_mandatory_10pct": False,
            "highway_tier_note": "Unitary Scottish Council acts as both Planning Authority and Local Roads Authority.",
            "vetting_fee_pct": 0.08,
            "commuted_sum_pct": 0.07,
        }

    if nation == "Northern Ireland" or code.startswith("N"):
        return {
            "nation": "Northern Ireland",
            "apc_applies": True,
            "security_regime_name": "NI Private Streets Preliminary Deposit / Road Bond",
            "street_security_statute": "Private Streets (Northern Ireland) Order 1980, Arts. 24 & 32",
            "adoption_instrument": "Private Streets (NI) Order 1980 Art. 32 Agreement & Bond with DfI Roads",
            "offsite_works_instrument": "Roads (NI) Order 1993 / Private Streets Order Art. 3(4C) Works Agreement",
            "planning_obligation_instrument": "Planning Act (Northern Ireland) 2011 s.76 Planning Agreement",
            "bng_regime": "NI Strategic Planning Policy Statement (SPPS) Ecological Assessment (England 10% Sch. 7A metric does not apply)",
            "bng_mandatory_10pct": False,
            "highway_tier_note": "Local Council handles s.76 planning permissions; Department for Infrastructure (DfI Roads) administers street bonds & adoption.",
            "vetting_fee_pct": 0.075,
            "commuted_sum_pct": 0.06,
        }

    if nation == "Wales" or code.startswith("W"):
        return {
            "nation": "Wales",
            "apc_applies": True,
            "security_regime_name": "Advance Payments Code (APC) — Section 220 Notice",
            "street_security_statute": "Highways Act 1980, Part XI (ss.204, 219–225 & Schedule 15)",
            "adoption_instrument": "Highways Act 1980 s.38 Adoption Agreement (exempts APC via s.219(4)(d))",
            "offsite_works_instrument": "Highways Act 1980 s.278 Highway Works Agreement",
            "planning_obligation_instrument": "Town and Country Planning Act 1990 s.106 Planning Obligation & CIL",
            "bng_regime": "Planning Policy Wales (Ed. 12) Net Benefit for Biodiversity & Green Infrastructure Statement",
            "bng_mandatory_10pct": False,
            "highway_tier_note": "Welsh Unitary Authority acts as both Local Planning Authority and Highway Authority.",
            "vetting_fee_pct": 0.085,
            "commuted_sum_pct": 0.08,
        }

    # England: check Inner London exemption under Highways Act 1980 s.204(1)
    if code in INNER_LONDON_ONS_CODES or la_type == "CC":
        return {
            "nation": "England",
            "apc_applies": False,
            "security_regime_name": "Inner London Part XI Statutory Exclusion (s.204(1) HA 1980)",
            "street_security_statute": "Highways Act 1980 s.204(1) — Part XI (APC ss.219–225) does not extend to Inner London",
            "adoption_instrument": "Highways Act 1980 s.38 / s.72 Dedication & Borough Performance Bond",
            "offsite_works_instrument": "Highways Act 1980 s.278 Agreement (Borough or TfL TLRN) + Mayoral CIL2",
            "planning_obligation_instrument": "Town and Country Planning Act 1990 s.106 + Borough CIL + Mayoral CIL2",
            "bng_regime": "Mandatory 10% Biodiversity Net Gain (Environment Act 2021 Sch. 7A), subject to ≤0.20 ha exemption (SI 2026/790 from 6 Aug 2026)",
            "bng_mandatory_10pct": True,
            "highway_tier_note": "Inner London Borough acts as LPA & local Highway Authority (TfL for Red Routes / TLRN); no s.220 APC notice applies.",
            "vetting_fee_pct": 0.10,
            "commuted_sum_pct": 0.10,
        }

    is_two_tier_district = la_type == "NMD" or code.startswith("E07")
    tier_note = (
        "Two-tier area: District/Borough Council is Local Planning Authority (S106/CIL); Upper-Tier County Council is Highway Authority (APC s.220, S38 & S278)."
        if is_two_tier_district
        else "Single-tier authority acts as both Local Planning Authority (S106/CIL) and Highway Authority (APC s.220, S38 & S278)."
    )

    return {
        "nation": "England",
        "apc_applies": True,
        "security_regime_name": "Advance Payments Code (APC) — Section 220 Notice",
        "street_security_statute": "Highways Act 1980, Part XI (ss.204, 219–225 & Schedule 15)",
        "adoption_instrument": "Highways Act 1980 s.38 Adoption Agreement (exempts APC cash lockup via s.219(4)(d))",
        "offsite_works_instrument": "Highways Act 1980 s.278 Highway Works Agreement",
        "planning_obligation_instrument": "Town and Country Planning Act 1990 s.106 Planning Obligation & Planning Act 2008 CIL",
        "bng_regime": "Mandatory 10% Biodiversity Net Gain (Environment Act 2021 Sch. 7A), subject to ≤0.20 ha small-site exemption (SI 2026/790 effective 6 Aug 2026)",
        "bng_mandatory_10pct": True,
        "highway_tier_note": tier_note,
        "vetting_fee_pct": 0.09,
        "commuted_sum_pct": 0.085,
    }
