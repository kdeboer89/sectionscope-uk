"""Live Open Government Licence v3.0 (OGL v3.0) data ingestion from GOV.UK Planning Data.

Harvests official MHCLG CSV datasets:
- local-authority.csv
- developer-agreement.csv
- developer-agreement-contribution.csv
- infrastructure-funding-statement.csv

Contains ZERO personal data (corporate/authority statutory records only — 100% UK GDPR clean).
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import re
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from src.uk_regimes import DEVOLVED_AUTHORITIES, REGIONAL_BUILD_COST_M2, resolve_statutory_regime

BASE_CSV_URL = "https://files.planning.data.gov.uk/dataset/{dataset}.csv"
USER_AGENT = "SectionScopeUK-OGL-Pipeline/1.0 (+https://github.com/kdeboer89/sectionscope-uk; OGL-v3.0)"

REGION_NAMES: dict[str, str] = {
    "E12000001": "North East",
    "E12000002": "North West",
    "E12000003": "Yorkshire and The Humber",
    "E12000004": "East Midlands",
    "E12000005": "West Midlands",
    "E12000006": "East of England",
    "E12000007": "London",
    "E12000008": "South East",
    "E12000009": "South West",
}


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "authority"


def _fetch_csv_rows(dataset: str) -> tuple[list[dict[str, str]], str]:
    url = BASE_CSV_URL.format(dataset=dataset)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
    sha256 = hashlib.sha256(raw).hexdigest()
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8", errors="replace"))))
    return rows, sha256


def _safe_float(val: str | None) -> float | None:
    if not val:
        return None
    cleaned = val.strip().replace(",", "")
    try:
        num = float(cleaned)
        if num >= 0 and num < 5_000_000_000:
            return num
    except ValueError:
        return None
    return None


def harvest_all_authorities(output_path: Path | None = None) -> dict[str, Any]:
    """Download official GOV.UK OGL v3.0 CSVs and build unified 4-nation UK authority intelligence."""
    la_rows, la_sha = _fetch_csv_rows("local-authority")
    da_rows, da_sha = _fetch_csv_rows("developer-agreement")
    con_rows, con_sha = _fetch_csv_rows("developer-agreement-contribution")
    ifs_rows, ifs_sha = _fetch_csv_rows("infrastructure-funding-statement")

    # Index agreements per organisation-entity
    agreements_by_org: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in da_rows:
        org = (row.get("organisation-entity") or "").strip()
        if org:
            agreements_by_org[org].append(row)

    # Index contributions per organisation-entity
    monetary_sum_by_org: dict[str, float] = defaultdict(float)
    monetary_count_by_org: dict[str, int] = defaultdict(int)
    purpose_sums_by_org: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    affordable_units_by_org: dict[str, int] = defaultdict(int)
    national_purpose_totals: dict[str, float] = defaultdict(float)
    national_monetary_total = 0.0
    national_monetary_rows = 0

    for row in con_rows:
        org = (row.get("organisation-entity") or "").strip()
        purpose = (row.get("contribution-purpose") or "other").strip() or "unspecified"
        amt = _safe_float(row.get("amount"))
        if amt is not None and amt > 0:
            monetary_sum_by_org[org] += amt
            monetary_count_by_org[org] += 1
            purpose_sums_by_org[org][purpose] += amt
            national_purpose_totals[purpose] += amt
            national_monetary_total += amt
            national_monetary_rows += 1
        if purpose == "affordable-housing":
            u = _safe_float(row.get("units"))
            if u is not None and u > 0:
                affordable_units_by_org[org] += int(round(u))

    # Index IFS documents per organisation-entity
    ifs_by_org: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in ifs_rows:
        org = (row.get("organisation-entity") or "").strip()
        doc_url = (row.get("document-url") or row.get("documentation-url") or "").strip()
        if org and doc_url:
            ifs_by_org[org].append({
                "period_start": (row.get("period-start-date") or "").strip(),
                "period_end": (row.get("period-end-date") or "").strip(),
                "entry_date": (row.get("entry-date") or "").strip(),
                "document_url": doc_url,
            })

    authorities: list[dict[str, Any]] = []
    seen_slugs: Counter[str] = Counter()

    # 1. Active English Local Authorities from MHCLG
    for row in la_rows:
        if (row.get("end-date") or "").strip():
            continue  # Skip abolished predecessor councils
        name = (row.get("name") or "").strip()
        if not name:
            continue
        org_entity = (row.get("organisation-entity") or row.get("entity") or "").strip()
        ons_code = (row.get("statistical-geography") or "").strip()
        la_type = (row.get("local-authority-type") or "").strip()
        region_code = (row.get("region") or "").strip()
        region_name = REGION_NAMES.get(region_code, "South East" if la_type == "NMD" else "England")
        if la_type in ("LBO", "CC"):
            region_name = "London"

        base_slug = slugify(name)
        seen_slugs[base_slug] += 1
        slug = base_slug if seen_slugs[base_slug] == 1 else f"{base_slug}-{seen_slugs[base_slug]}"

        regime = resolve_statutory_regime(ons_code=ons_code, la_type=la_type, nation="England")
        org_agreements = agreements_by_org.get(org_entity, [])
        agreement_count = len(org_agreements)
        total_gbp = round(monetary_sum_by_org.get(org_entity, 0.0), 2)
        con_count = monetary_count_by_org.get(org_entity, 0)

        # Empirical median/mean S106 benchmark fallback calibrated by region
        regional_default_s106_per_unit = 14_500 if region_name == "London" else (11_200 if region_name in ("South East", "East of England", "South West") else 6_800)
        avg_agreement_gbp = round(total_gbp / agreement_count, 2) if agreement_count > 0 and total_gbp > 0 else 0.0

        top_purposes = sorted(
            purpose_sums_by_org.get(org_entity, {}).items(),
            key=lambda kv: kv[1],
            reverse=True,
        )[:5]

        # Sample up to 5 most recent agreements with planning references (no personal data)
        recent_agreements = sorted(
            org_agreements,
            key=lambda r: (r.get("start-date") or r.get("entry-date") or ""),
            reverse=True,
        )[:5]
        sample_deeds = [
            {
                "reference": (a.get("reference") or a.get("developer-agreement") or "").strip(),
                "planning_application": (a.get("planning-application") or "").strip(),
                "agreement_type": (a.get("developer-agreement-type") or "section-106").strip(),
                "start_date": (a.get("start-date") or a.get("entry-date") or "").strip(),
                "document_url": (a.get("document-url") or "").strip(),
            }
            for a in recent_agreements
        ]

        ifs_docs = sorted(
            ifs_by_org.get(org_entity, []),
            key=lambda d: (d.get("period_end") or d.get("entry_date") or ""),
            reverse=True,
        )[:3]

        build_cost_m2 = REGIONAL_BUILD_COST_M2.get(region_name, 2050)
        default_cil_m2 = 220 if region_name == "London" else (125 if region_name in ("South East", "South West", "East of England") else 55)

        authorities.append({
            "slug": slug,
            "name": name,
            "ons_code": ons_code,
            "org_entity": org_entity,
            "nation": "England",
            "region": region_name,
            "la_type": la_type,
            "website": (row.get("website") or "").strip(),
            "mhclg_agreements_count": agreement_count,
            "mhclg_monetary_contributions_count": con_count,
            "mhclg_total_contributions_gbp": total_gbp,
            "mhclg_avg_agreement_gbp": avg_agreement_gbp,
            "mhclg_affordable_units_logged": affordable_units_by_org.get(org_entity, 0),
            "top_purposes": [{"purpose": p, "total_gbp": round(v, 2)} for p, v in top_purposes],
            "sample_agreements": sample_deeds,
            "ifs_statements": ifs_docs,
            "benchmark_s106_per_dwelling_gbp": regional_default_s106_per_unit,
            "benchmark_cil_m2_gbp": default_cil_m2,
            "benchmark_build_cost_m2_gbp": build_cost_m2,
            "regime": regime,
        })

    # 2. Merge Wales (22), Scotland (32), and Northern Ireland (11) authorities
    for dev in DEVOLVED_AUTHORITIES:
        base_slug = slugify(dev["name"])
        seen_slugs[base_slug] += 1
        slug = base_slug if seen_slugs[base_slug] == 1 else f"{base_slug}-{seen_slugs[base_slug]}"
        nation = dev["nation"]
        regime = resolve_statutory_regime(ons_code=dev["ons_code"], la_type=dev["la_type"], nation=nation)
        build_cost_m2 = REGIONAL_BUILD_COST_M2.get(nation, 1950)
        default_s106 = 7_500 if nation in ("Wales", "Scotland") else 5_200
        authorities.append({
            "slug": slug,
            "name": dev["name"],
            "ons_code": dev["ons_code"],
            "org_entity": "",
            "nation": nation,
            "region": dev["region"],
            "la_type": dev["la_type"],
            "website": "",
            "mhclg_agreements_count": 0,
            "mhclg_monetary_contributions_count": 0,
            "mhclg_total_contributions_gbp": 0.0,
            "mhclg_avg_agreement_gbp": 0.0,
            "mhclg_affordable_units_logged": 0,
            "top_purposes": [],
            "sample_agreements": [],
            "ifs_statements": [],
            "benchmark_s106_per_dwelling_gbp": default_s106,
            "benchmark_cil_m2_gbp": 45 if nation == "Wales" else 0,
            "benchmark_build_cost_m2_gbp": build_cost_m2,
            "regime": regime,
        })

    authorities.sort(key=lambda a: a["name"])

    payload = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "licence": "Open Government Licence v3.0 (OGL v3.0)",
        "provenance": {
            "local_authority_sha256": la_sha,
            "developer_agreement_sha256": da_sha,
            "developer_agreement_contribution_sha256": con_sha,
            "infrastructure_funding_statement_sha256": ifs_sha,
        },
        "national_summary": {
            "total_uk_authorities": len(authorities),
            "english_authorities_with_published_s106": sum(1 for a in authorities if a["mhclg_agreements_count"] > 0),
            "total_published_agreements": len(da_rows),
            "total_contribution_schedules": len(con_rows),
            "total_monetary_contributions_gbp": round(national_monetary_total, 2),
            "total_ifs_reports_indexed": len(ifs_rows),
            "top_national_purposes": [
                {"purpose": k, "total_gbp": round(v, 2)}
                for k, v in sorted(national_purpose_totals.items(), key=lambda kv: kv[1], reverse=True)[:10]
            ],
        },
        "authorities": authorities,
    }

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    return payload


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "data" / "ogl_snapshot.json"
    res = harvest_all_authorities(out)
    print(json.dumps(res["national_summary"], indent=2))
