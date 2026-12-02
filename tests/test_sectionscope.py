"""Automated statutory, mathematical, SEO, and legal compliance test suite for SectionScope UK."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_site import compile_site
from src.calculator import SiteInputs, calculate_non_residential_sdlt_gbp, evaluate_site_liability
from src.uk_regimes import resolve_statutory_regime


def test_four_nation_and_inner_london_statutory_regimes():
    # Inner London: Highways Act 1980 s.204(1) excludes Part XI (APC)
    westminster = resolve_statutory_regime("E09000033", "LBO", "England")
    assert westminster["apc_applies"] is False
    assert "s.204(1)" in westminster["street_security_statute"]
    assert westminster["bng_mandatory_10pct"] is True

    # Two-tier English District: APC applies + County Highway Authority split noted
    wychavon = resolve_statutory_regime("E07000238", "NMD", "England")
    assert wychavon["apc_applies"] is True
    assert "Two-tier" in wychavon["highway_tier_note"]

    # Wales: APC applies under HA 1980, devolved PPW biodiversity
    cardiff = resolve_statutory_regime("W06000015", "WUA", "Wales")
    assert cardiff["apc_applies"] is True
    assert cardiff["bng_mandatory_10pct"] is False

    # Scotland: Roads (Scotland) Act 1984 s.17 Road Bond & s.75 Planning Obligation
    edinburgh = resolve_statutory_regime("S12000036", "SCO", "Scotland")
    assert "Roads (Scotland) Act 1984" in edinburgh["street_security_statute"]
    assert "s.75" in edinburgh["planning_obligation_instrument"]

    # Northern Ireland: Private Streets (NI) Order 1980 & Planning Act (NI) 2011 s.76
    belfast = resolve_statutory_regime("N09000003", "NID", "Northern Ireland")
    assert "Private Streets (Northern Ireland) Order 1980" in belfast["street_security_statute"]
    assert "s.76" in belfast["planning_obligation_instrument"]


def test_si_2026_790_small_site_bng_exemption_and_disapplication():
    base_kwargs = dict(
        dwellings=4,
        total_gia_m2=380.0,
        estate_road_length_m=40.0,
        carriageway_width_m=5.0,
        footway_width_m=1.8,
        s278_complexity="bellmouth",
        cil_rate_m2=100.0,
        s106_per_dwelling_gbp=5000.0,
        gdv_total_gbp=1_650_000.0,
        build_cost_m2_gbp=2100.0,
    )
    exempt = evaluate_site_liability(
        SiteInputs(site_area_ha=0.18, has_priority_habitat=False, **base_kwargs)
    )
    assert exempt["bng_exempt_small_site"] is True
    assert exempt["bng_estimated_cost_gbp"] == 0.0

    priority_override = evaluate_site_liability(
        SiteInputs(site_area_ha=0.18, has_priority_habitat=True, **base_kwargs)
    )
    assert priority_override["bng_exempt_small_site"] is False
    assert priority_override["bng_estimated_cost_gbp"] > 3_000.0

    larger_site = evaluate_site_liability(
        SiteInputs(site_area_ha=0.25, has_priority_habitat=False, **base_kwargs)
    )
    assert larger_site["bng_exempt_small_site"] is False
    assert larger_site["bng_estimated_cost_gbp"] > 5_000.0


def test_non_residential_sdlt_and_rlv_sensitivity():
    assert calculate_non_residential_sdlt_gbp(140_000) == 0.0
    assert calculate_non_residential_sdlt_gbp(200_000) == 1_000.0
    assert calculate_non_residential_sdlt_gbp(500_000) == 14_500.0

    res = evaluate_site_liability(
        SiteInputs(
            dwellings=12,
            total_gia_m2=1140.0,
            site_area_ha=0.42,
            has_priority_habitat=False,
            estate_road_length_m=95.0,
            carriageway_width_m=5.5,
            footway_width_m=2.0,
            s278_complexity="bellmouth",
            cil_rate_m2=125.0,
            s106_per_dwelling_gbp=11200.0,
            gdv_total_gbp=5_700_000.0,
            build_cost_m2_gbp=2100.0,
        )
    )
    assert res["apc_or_s38_bond_principal_gbp"] > res["adoptable_road_works_gbp"]
    assert res["cash_vs_surety_saving_gbp"] > 0
    assert res["max_sensible_land_bid_gbp"] > 0
    # Higher GDV row (+10%) must yield higher land bid than -10% GDV row
    low_gdv_bid = res["sensitivity_grid"][0]["cells"][1]["max_bid_gbp"]
    high_gdv_bid = res["sensitivity_grid"][-1]["cells"][1]["max_bid_gbp"]
    assert high_gdv_bid > low_gdv_bid


def test_compiled_dist_seo_and_compliance():
    summary = compile_site(use_cached_snapshot=True)
    assert summary["pages_built"] >= 395

    dist = ROOT / "dist"
    home_html = (dist / "index.html").read_text(encoding="utf-8")
    assert len(re.findall(r"<h1\b", home_html)) == 1
    assert "Open Government Licence v3.0" in home_html
    assert "Legal Services Act 2007" in home_html
    assert "FSMA 2000" in home_html
    assert "document.cookie" not in (dist / "assets" / "app.js").read_text(encoding="utf-8")

    sitemap = (dist / "sitemap.xml").read_text(encoding="utf-8")
    assert "<urlset" in sitemap
    assert "/councils/westminster-city-council/" in sitemap or "/councils/city-of-westminster/" in sitemap or "westminster" in sitemap
    assert "/councils/cardiff-council/" in sitemap
    assert "/councils/city-of-edinburgh-council/" in sitemap
    assert "/councils/belfast-city-council/" in sitemap
