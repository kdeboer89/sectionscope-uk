"""Deterministic UK Pre-Acquisition Statutory Infrastructure & Residual Land Value Engine.

Note: Produces parametric engineering & open-data cost calculations for B2B screening.
Not a RICS Red Book valuation, reserved legal instrument, or FCA-regulated financial advice.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SiteInputs:
    dwellings: int
    total_gia_m2: float
    site_area_ha: float
    has_priority_habitat: bool
    estate_road_length_m: float
    carriageway_width_m: float
    footway_width_m: float
    s278_complexity: str  # "none" | "bellmouth" | "ghost_island" | "signalised"
    cil_rate_m2: float
    s106_per_dwelling_gbp: float
    gdv_total_gbp: float
    build_cost_m2_gbp: float
    target_profit_pct_gdV: float = 0.20
    finance_rate_pa: float = 0.07
    programme_months: int = 18
    apc_applies: bool = True
    bng_mandatory_10pct: bool = True
    vetting_fee_pct: float = 0.09
    commuted_sum_pct: float = 0.085


S278_COMPLEXITY_COSTS: dict[str, float] = {
    "none": 0.0,
    "bellmouth": 48_000.0,       # Standard priority bellmouth / dropped kerb tie-in + TRO
    "ghost_island": 165_000.0,   # Right-turn ghost island / pedestrian refuge / resurfacing
    "signalised": 385_000.0,     # Signalised junction / mini-roundabout + utility diversions
}


def calculate_non_residential_sdlt_gbp(land_price: float) -> float:
    """Calculate England & NI Non-Residential / Development Land SDLT (Finance Act 2003 rates):
    0% up to £150,000; 2% on £150,001–£250,000; 5% above £250,000.
    """
    if land_price <= 150_000:
        return 0.0
    if land_price <= 250_000:
        return (land_price - 150_000) * 0.02
    return (100_000 * 0.02) + (land_price - 250_000) * 0.05


def evaluate_site_liability(inp: SiteInputs) -> dict[str, Any]:
    """Compute statutory S38/APC bond, S278, S106, CIL, 2026 BNG & Residual Land Value."""
    # 1. Estate Road Construction & APC / S38 Bond Exposure (Q3 2026 Highway Authority unit rates)
    carriageway_area_m2 = max(0.0, inp.estate_road_length_m * inp.carriageway_width_m)
    footway_area_m2 = max(0.0, inp.estate_road_length_m * inp.footway_width_m)

    # £195/m² adoptable carriageway construction + £115/m² adoptable footway + £410/m storm drainage, kerbs & street lighting
    adoptable_road_works_gbp = (
        carriageway_area_m2 * 195.0
        + footway_area_m2 * 115.0
        + max(0.0, inp.estate_road_length_m) * 410.0
    )

    # Statutory APC Notice / Road Bond requires 100% security of estimated street works (+10% authority contingency)
    apc_or_s38_bond_principal_gbp = round(adoptable_road_works_gbp * 1.10, 2) if inp.estate_road_length_m > 0 else 0.0
    s38_vetting_inspection_fee_gbp = round(
        max(2_500.0, adoptable_road_works_gbp * inp.vetting_fee_pct) + 3_500.0, 2
    ) if inp.estate_road_length_m > 0 else 0.0
    s38_commuted_maintenance_gbp = round(adoptable_road_works_gbp * inp.commuted_sum_pct, 2)
    surety_bond_annual_premium_gbp = round(apc_or_s38_bond_principal_gbp * 0.025, 2)
    cash_deposit_opportunity_cost_gbp = round(
        apc_or_s38_bond_principal_gbp * inp.finance_rate_pa * (inp.programme_months / 12.0), 2
    )

    # 2. Off-site Section 278 / Existing Highway Works
    s278_works_gbp = S278_COMPLEXITY_COSTS.get(inp.s278_complexity, 0.0)
    s278_fees_and_commuted_gbp = round(s278_works_gbp * 0.16 + (3_000.0 if s278_works_gbp > 0 else 0.0), 2)

    # 3. Section 106 & CIL Statutory Contributions
    s106_total_gbp = round(max(0, inp.dwellings) * max(0.0, inp.s106_per_dwelling_gbp), 2)
    # Note: 100m² minor exemption does NOT apply to new dwellings under CIL Reg 42(2)
    cil_total_gbp = round(max(0.0, inp.total_gia_m2) * max(0.0, inp.cil_rate_m2), 2)

    # 4. 2026 Biodiversity Net Gain (BNG) Screening — SI 2026/790 (effective 6 Aug 2026)
    bng_exempt_small_site = (
        inp.bng_mandatory_10pct
        and inp.site_area_ha <= 0.20
        and not inp.has_priority_habitat
    )
    if not inp.bng_mandatory_10pct:
        bng_status = "Devolved Biodiversity Policy (Non-Sch. 7A)"
        bng_estimated_cost_gbp = round(max(1_800.0, inp.site_area_ha * 6_500.0), 2)
    elif bng_exempt_small_site:
        bng_status = "EXEMPT under SI 2026/790 (≤0.20 ha & zero priority habitat)"
        bng_estimated_cost_gbp = 0.0
    else:
        bng_status = "MANDATORY 10% BNG + 30-Yr S106/Covenant Management"
        # Baseline ecology + BNG metric + off-site statutory/market habitat units (~£28k/unit * 0.35 units/ha + £3.2k ecology)
        bng_estimated_cost_gbp = round(3_200.0 + max(0.1, inp.site_area_ha) * 11_500.0, 2)

    total_statutory_infrastructure_gbp = round(
        s38_vetting_inspection_fee_gbp
        + s38_commuted_maintenance_gbp
        + surety_bond_annual_premium_gbp
        + s278_works_gbp
        + s278_fees_and_commuted_gbp
        + s106_total_gbp
        + cil_total_gbp
        + bng_estimated_cost_gbp,
        2,
    )

    # 5. Residual Land Value (RLV) Appraisal (ONS OPI Q3 2026 Base)
    def compute_rlv(gdv: float, build_m2: float) -> tuple[float, float]:
        base_build = inp.total_gia_m2 * build_m2
        externals = base_build * 0.10 + adoptable_road_works_gbp
        prof_fees = (base_build + externals) * 0.10
        contingency = (base_build + externals) * 0.05
        sales_legal = gdv * 0.03
        target_profit = gdv * inp.target_profit_pct_gdV
        # S-curve finance (~55% average debt utilisation on build + statutory costs over programme)
        build_finance = (
            (base_build + externals + prof_fees + contingency + total_statutory_infrastructure_gbp)
            * 0.55
            * inp.finance_rate_pa
            * (inp.programme_months / 12.0)
        )
        gross_residual_before_land_costs = (
            gdv
            - base_build
            - externals
            - prof_fees
            - contingency
            - total_statutory_infrastructure_gbp
            - sales_legal
            - target_profit
            - build_finance
        )
        if gross_residual_before_land_costs <= 0:
            return round(gross_residual_before_land_costs, 2), 0.0

        # Solve iteratively for Net Land Bid after Land Finance + Legal (1.75%) + Non-Res SDLT
        land_bid = gross_residual_before_land_costs * 0.88
        for _ in range(12):
            sdlt = calculate_non_residential_sdlt_gbp(max(0.0, land_bid))
            land_acq_fees = max(0.0, land_bid) * 0.0175
            land_finance = max(0.0, land_bid + sdlt + land_acq_fees) * inp.finance_rate_pa * (inp.programme_months / 12.0)
            land_bid = gross_residual_before_land_costs - sdlt - land_acq_fees - land_finance
        sdlt_final = calculate_non_residential_sdlt_gbp(max(0.0, land_bid))
        return round(land_bid, 2), round(sdlt_final, 2)

    max_land_bid_gbp, sdlt_gbp = compute_rlv(inp.gdv_total_gbp, inp.build_cost_m2_gbp)

    # ±5% and ±10% GDV vs Build Cost sensitivity grid
    sensitivity_grid: list[dict[str, Any]] = []
    for gdv_delta in (-0.10, -0.05, 0.0, 0.05, 0.10):
        row_cells = []
        for cost_delta in (-0.10, 0.0, 0.10):
            bid, _ = compute_rlv(
                inp.gdv_total_gbp * (1.0 + gdv_delta),
                inp.build_cost_m2_gbp * (1.0 + cost_delta),
            )
            row_cells.append({"build_delta_pct": int(cost_delta * 100), "max_bid_gbp": bid})
        sensitivity_grid.append({"gdv_delta_pct": int(gdv_delta * 100), "cells": row_cells})

    return {
        "adoptable_road_works_gbp": round(adoptable_road_works_gbp, 2),
        "apc_or_s38_bond_principal_gbp": apc_or_s38_bond_principal_gbp,
        "s38_vetting_inspection_fee_gbp": s38_vetting_inspection_fee_gbp,
        "s38_commuted_maintenance_gbp": s38_commuted_maintenance_gbp,
        "surety_bond_annual_premium_gbp": surety_bond_annual_premium_gbp,
        "cash_deposit_opportunity_cost_gbp": cash_deposit_opportunity_cost_gbp,
        "cash_vs_surety_saving_gbp": round(
            max(0.0, cash_deposit_opportunity_cost_gbp - surety_bond_annual_premium_gbp * (inp.programme_months / 12.0)),
            2,
        ),
        "s278_works_gbp": s278_works_gbp,
        "s278_fees_and_commuted_gbp": s278_fees_and_commuted_gbp,
        "s106_total_gbp": s106_total_gbp,
        "cil_total_gbp": cil_total_gbp,
        "bng_exempt_small_site": bng_exempt_small_site,
        "bng_status": bng_status,
        "bng_estimated_cost_gbp": bng_estimated_cost_gbp,
        "total_statutory_infrastructure_gbp": total_statutory_infrastructure_gbp,
        "statutory_pct_of_gdv": round(
            (total_statutory_infrastructure_gbp / inp.gdv_total_gbp) * 100.0, 2
        ) if inp.gdv_total_gbp > 0 else 0.0,
        "sdlt_gbp": sdlt_gbp,
        "max_sensible_land_bid_gbp": max_land_bid_gbp,
        "sensitivity_grid": sensitivity_grid,
    }
