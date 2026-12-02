"""Static Web Application & 394-Council Programmatic SEO Compiler for SectionScope UK."""

from __future__ import annotations

import html
import json
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.calculator import SiteInputs, evaluate_site_liability
from src.harvest_ogl import harvest_all_authorities


def fmt_gbp(val: float) -> str:
    sign = "-" if val < 0 else ""
    return f"{sign}£{round(abs(val)):,}"


def esc(text: Any) -> str:
    return html.escape(str(text if text is not None else ""))


def render_header(rel_prefix: str = "") -> str:
    return f"""<header class="site-header">
  <div class="container header-inner">
    <a class="brand-mark" href="{rel_prefix}index.html" id="nav-brand-home">
      <span class="brand-crest" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M3 21h18M5 21V7l7-4 7 4v14M9 10h6M9 14h6M9 18h6"/>
        </svg>
      </span>
      <span>
        <span class="brand-text-title">SectionScope UK</span>
        <span class="brand-text-sub">S106 · S38 · S278 · APC · BNG 2026</span>
      </span>
    </a>
    <nav class="site-nav" aria-label="Primary">
      <a href="{rel_prefix}index.html#workbench-root" id="nav-workbench">Appraisal Workbench</a>
      <a href="{rel_prefix}councils/index.html" id="nav-councils">394 UK Authorities</a>
      <a href="{rel_prefix}legal/methodology.html" id="nav-methodology">Statutory Methodology</a>
      <a href="{rel_prefix}index.html#pricing" class="btn btn-primary btn-sm" id="nav-pricing-cta">B2B Dossier (£39)</a>
    </nav>
  </div>
</header>"""


def render_footer(rel_prefix: str = "", generated_utc: str = "") -> str:
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div>
        <strong style="color:#fff;font-size:15px;">SectionScope UK Digital Intelligence</strong>
        <p style="margin:8px 0 12px;color:hsl(212,14%,74%);max-width:52ch;">
          Automated pre-acquisition statutory infrastructure, Advance Payments Code (APC) street-security bond,
          Section 38/278 highways, Section 106, CIL &amp; 2026 Biodiversity Net Gain screening across all 394 UK Local Planning &amp; Roads Authorities.
        </p>
        <span class="tag tag-emerald">Cookie-Free Architecture (PECR / UK GDPR Clean)</span>
      </div>
      <div>
        <strong style="color:#fff;">Directory &amp; Documentation</strong>
        <ul style="list-style:none;padding:0;margin:10px 0 0;line-height:2;">
          <li><a href="{rel_prefix}index.html">Interactive Site Workbench</a></li>
          <li><a href="{rel_prefix}councils/index.html">UK Council Obligation Directory (394)</a></li>
          <li><a href="{rel_prefix}legal/methodology.html">Statutory Citations &amp; OGL v3.0 Sources</a></li>
          <li><a href="{rel_prefix}sitemap.xml">XML Sitemap</a></li>
        </ul>
      </div>
      <div>
        <strong style="color:#fff;">UK Legal &amp; Compliance</strong>
        <ul style="list-style:none;padding:0;margin:10px 0 0;line-height:2;">
          <li><a href="{rel_prefix}legal/terms.html">B2B Terms of Supply &amp; E-Commerce Notice</a></li>
          <li><a href="{rel_prefix}legal/privacy.html">UK GDPR &amp; Zero-Cookie Privacy Notice</a></li>
        </ul>
        <p style="margin:10px 0 0;font-family:var(--font-mono);font-size:11px;color:hsl(212,14%,66%);">
          Snapshot synced: {esc(generated_utc)}
        </p>
      </div>
    </div>
    <div class="legal-disclaimer-bar">
      <strong>Open Government Licence v3.0 &amp; Regulatory Boundary:</strong> Contains public sector information licensed under the
      <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/" target="_blank" rel="noopener">Open Government Licence v3.0</a>
      (MHCLG Planning Data, ONS Geography, UK Primary &amp; Secondary Legislation). SectionScope UK is a B2B factual open-data and parametric engineering cost-calculation tool.
      Outputs do <strong>not</strong> constitute a RICS Red Book valuation, reserved legal activities or legal advice under the Legal Services Act 2007, or regulated financial/credit advice under FSMA 2000.
      Always verify signed deeds, local authority CIL charging schedules, and official CON29 highway status enquiries prior to unconditional exchange.
    </div>
  </div>
</footer>"""


def build_home_page(snapshot: dict[str, Any], commerce: dict[str, Any]) -> str:
    ns = snapshot["national_summary"]
    base_url = commerce["base_url"].rstrip("/")
    json_ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "SectionScope UK — Section 106, S38/S278, APC Bond & BNG Site Appraisal Engine",
        "applicationCategory": "BusinessApplication",
        "operatingSystem": "Web",
        "url": f"{base_url}/",
        "description": "Instant UK B2B pre-acquisition screening for Advance Payments Code (s.219-225 HA 1980) road bonds, Section 38/278 highway agreements, empirical MHCLG Section 106 obligations, CIL, 2026 BNG (SI 2026/790), and Residual Land Value.",
        "offers": [
            {"@type": "Offer", "name": "Single-Site Liability Dossier", "price": "39.00", "priceCurrency": "GBP"},
            {"@type": "Offer", "name": "Practice Unlimited Pass", "price": "99.00", "priceCurrency": "GBP"},
        ],
    })

    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>SectionScope UK | Section 106, Section 38/278, APC Bond &amp; 2026 BNG Pre-Acquisition Calculator</title>
  <meta name="description" content="Instant UK B2B pre-acquisition liability screening across 394 authorities: Advance Payments Code (s.220) road bonds, S38/S278 fees, £1.46bn official MHCLG Section 106 data, SI 2026/790 BNG exemption &amp; Residual Land Value.">
  <link rel="canonical" href="{base_url}/">
  <link rel="stylesheet" href="assets/styles.css">
  <script type="application/ld+json">{json_ld}</script>
</head>
<body>
{render_header("")}

<main>
  <section class="hero-section">
    <div class="container hero-grid">
      <div>
        <p class="eyebrow-ledger">UK Four-Nation Statutory Infrastructure &amp; Street-Security Intelligence</p>
        <h1 class="editorial-title">Price every Section&nbsp;106, Section&nbsp;38/278 &amp; APC road-bond deduction before you bid on land.</h1>
        <p class="hero-lead">
          Built for UK SME housebuilders, land buyers, planning consultants, RICS surveyors, and development finance brokers.
          Screen statutory street-security regimes, empirical council developer obligations, the August&nbsp;2026
          <code>SI&nbsp;2026/790</code> BNG small-site exemption, and Q3&nbsp;2026 Residual Land Value in seconds—not 20 working days.
        </p>
        <div style="display:flex;gap:12px;flex-wrap:wrap;" class="no-print">
          <a href="#workbench-root" class="btn btn-primary" id="hero-cta-workbench">Run Site Liability Screen</a>
          <a href="councils/index.html" class="btn btn-secondary" id="hero-cta-directory">Browse 394 Council Registers</a>
        </div>
      </div>

      <aside class="ledger-strip" aria-label="Live GOV.UK Open Data Ledger">
        <p class="ledger-strip-title">Verified GOV.UK OGL v3.0 Empirical Baseline</p>
        <div class="stat-pair-grid">
          <div>
            <span class="stat-value">{fmt_gbp(ns["total_monetary_contributions_gbp"])}</span>
            <span class="stat-label">MHCLG Monetary Obligations</span>
          </div>
          <div>
            <span class="stat-value">{ns["total_published_agreements"]:,}</span>
            <span class="stat-label">Published S106 / CIL Deeds</span>
          </div>
          <div>
            <span class="stat-value">{ns["total_uk_authorities"]}</span>
            <span class="stat-label">UK Planning &amp; Roads Authorities</span>
          </div>
          <div>
            <span class="stat-value">{ns["total_ifs_reports_indexed"]}</span>
            <span class="stat-label">Council IFS Statements Linked</span>
          </div>
        </div>
      </aside>
    </div>
  </section>

  <section class="workbench-section" id="workbench-root">
    <div class="container workbench-grid">
      <!-- Left Column: Parametric Inputs -->
      <div class="panel no-print">
        <div class="panel-header">
          <h2 class="panel-title">1. Site &amp; Infrastructure Parameters</h2>
          <span class="tag tag-emerald">Live Postcode + OGL</span>
        </div>
        <div class="panel-body">
          <div class="field-group">
            <label class="field-label" for="inp-postcode">
              UK Site Postcode
              <span class="field-hint">Auto-detects LPA &amp; Highway County</span>
            </label>
            <div class="input-row">
              <input type="text" id="inp-postcode" placeholder="e.g. WR10 1AA, SW1A 1AA, CF10 1EP" autocomplete="postal-code">
              <button type="button" class="btn btn-secondary btn-sm" id="btn-postcode">Resolve</button>
            </div>
            <div id="postcode-status" style="font-size:11.5px;color:var(--ink-muted);margin-top:5px;">
              Resolves England (1 &amp; 2-tier), Inner London, Wales, Scotland &amp; NI.
            </div>
          </div>

          <div class="field-group">
            <label class="field-label" for="inp-authority">Local Planning / Roads Authority</label>
            <select id="inp-authority"></select>
          </div>

          <div class="section-divider-label">Scheme Quantum &amp; 2026 BNG Trigger</div>
          <div class="two-col-fields">
            <div class="field-group">
              <label class="field-label" for="inp-dwellings">Dwellings</label>
              <input type="number" id="inp-dwellings" value="12" min="1" max="2500" step="1">
            </div>
            <div class="field-group">
              <label class="field-label" for="inp-gia">Total GIA (m²)</label>
              <input type="number" id="inp-gia" value="1140" min="50" max="250000" step="10">
            </div>
          </div>

          <div class="field-group">
            <label class="field-label" for="inp-area-ha">
              Gross Site Area (hectares)
              <span class="field-hint">≤0.20 ha: SI 2026/790 check</span>
            </label>
            <input type="number" id="inp-area-ha" value="0.42" min="0.02" max="200" step="0.02">
            <label class="checkbox-line" for="inp-priority-hab">
              <input type="checkbox" id="inp-priority-hab">
              <span>Onsite priority / irreplaceable habitat present (disapplies 0.20 ha exemption)</span>
            </label>
          </div>

          <div class="section-divider-label">Estate Roads (APC / S38) &amp; Off-Site S278</div>
          <div class="field-group">
            <label class="field-label" for="inp-road-len">
              New Adoptable / Private Street Length (m)
              <span class="field-hint">Triggers s.220 APC / Bond</span>
            </label>
            <input type="number" id="inp-road-len" value="95" min="0" max="5000" step="5">
          </div>

          <div class="two-col-fields">
            <div class="field-group">
              <label class="field-label" for="inp-cw-width">Carriageway (m)</label>
              <input type="number" id="inp-cw-width" value="5.5" min="3.0" max="12.0" step="0.1">
            </div>
            <div class="field-group">
              <label class="field-label" for="inp-fw-width">Footways Total (m)</label>
              <input type="number" id="inp-fw-width" value="2.0" min="0.0" max="6.0" step="0.5">
            </div>
          </div>

          <div class="field-group">
            <label class="field-label" for="inp-s278">Off-Site Section 278 Highway Works</label>
            <select id="inp-s278">
              <option value="none">None (existing compliant adoptable access)</option>
              <option value="bellmouth" selected>Standard Bellmouth / Footway Tie-in &amp; TRO (~£48k)</option>
              <option value="ghost_island">Right-Turn Ghost Island / Pedestrian Refuge (~£165k)</option>
              <option value="signalised">Signalised Junction / Mini-Roundabout &amp; Stats (~£385k)</option>
            </select>
          </div>

          <div class="section-divider-label">Planning Taxes &amp; Appraisal Benchmarks</div>
          <div class="two-col-fields">
            <div class="field-group">
              <label class="field-label" for="inp-s106">S106 (£ / unit)</label>
              <input type="number" id="inp-s106" value="11200" min="0" max="150000" step="250">
            </div>
            <div class="field-group">
              <label class="field-label" for="inp-cil">Indexed CIL (£/m²)</label>
              <input type="number" id="inp-cil" value="125" min="0" max="950" step="5">
            </div>
          </div>

          <div class="two-col-fields">
            <div class="field-group">
              <label class="field-label" for="inp-gdv">Scheme GDV (£)</label>
              <input type="number" id="inp-gdv" value="5700000" min="100000" max="500000000" step="25000">
            </div>
            <div class="field-group">
              <label class="field-label" for="inp-build-cost">Build Cost (£/m²)</label>
              <input type="number" id="inp-build-cost" value="2160" min="1200" max="6500" step="20">
            </div>
          </div>

          <div class="field-group" style="margin-bottom:0;">
            <label class="field-label" for="inp-profit-pct">Target Developer Margin (% of GDV)</label>
            <input type="number" id="inp-profit-pct" value="20" min="10" max="30" step="0.5">
          </div>
        </div>
      </div>

      <!-- Right Column: Live Statutory & RLV Output -->
      <div class="panel">
        <div class="panel-header">
          <div>
            <h2 class="panel-title" id="out-auth-name">Select Authority</h2>
            <div id="out-auth-meta" style="font-family:var(--font-mono);font-size:11.5px;color:var(--ink-muted);margin-top:2px;"></div>
          </div>
          <a href="councils/index.html" id="out-council-profile-link" class="no-print" style="font-size:12.5px;font-weight:600;">Council Profile →</a>
        </div>

        <div class="panel-body">
          <div class="kpi-banner">
            <div class="kpi-box">
              <span class="kpi-box-label">Direct Statutory Deductions</span>
              <span class="kpi-box-val" id="kpi-statutory-total">£0</span>
              <span class="kpi-box-sub" id="kpi-statutory-sub">0.0% of GDV</span>
            </div>
            <div class="kpi-box">
              <span class="kpi-box-label">APC / S38 Road Bond Security</span>
              <span class="kpi-box-val" id="kpi-bond-principal">£0</span>
              <span class="kpi-box-sub" id="kpi-bond-sub">110% street works bond</span>
            </div>
            <div class="kpi-box highlight">
              <span class="kpi-box-label">Max Sensible Land Bid (RLV)</span>
              <span class="kpi-box-val" id="kpi-max-bid">£0</span>
              <span class="kpi-box-sub" id="kpi-max-bid-sub">Net of SDLT &amp; finance</span>
            </div>
          </div>

          <!-- Instant Free Statutory Regime Breakdown -->
          <div class="regime-card">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">
              <strong style="font-size:14px;">Applicable Statutory Street-Security &amp; Obligation Regime</strong>
              <span class="tag tag-amber" id="out-apc-badge">Advance Payments Code</span>
            </div>
            <dl class="regime-dl">
              <dt>Street Security Statute</dt>
              <dd id="out-statute">—</dd>
              <dt>Adoption &amp; Exemption</dt>
              <dd id="out-adoption">—</dd>
              <dt>Off-Site Highway Works</dt>
              <dd id="out-s278-inst">—</dd>
              <dt>Authority Governance</dt>
              <dd id="out-tier-note">—</dd>
              <dt>2026 Biodiversity Rule</dt>
              <dd id="out-bng-status">—</dd>
            </dl>
          </div>

          <!-- Proportional Waterfall -->
          <div class="waterfall-wrap">
            <div style="display:flex;justify-content:space-between;font-size:12px;font-weight:600;margin-bottom:6px;">
              <span>Statutory Cost Composition</span>
              <span style="font-family:var(--font-mono);color:var(--ink-muted);">S106 · CIL · S38/APC · S278 · BNG</span>
            </div>
            <div class="waterfall-track">
              <div id="wf-s106" class="wf-seg" style="background:hsl(164,62%,24%);width:35%;"></div>
              <div id="wf-cil" class="wf-seg" style="background:hsl(196,55%,36%);width:25%;"></div>
              <div id="wf-s38" class="wf-seg" style="background:hsl(36,76%,44%);width:15%;"></div>
              <div id="wf-s278" class="wf-seg" style="background:hsl(16,68%,48%);width:15%;"></div>
              <div id="wf-bng" class="wf-seg" style="background:hsl(94,42%,38%);width:10%;"></div>
            </div>
            <div class="wf-legend">
              <span><i class="wf-dot" style="background:hsl(164,62%,24%);"></i>Section 106 / s.75</span>
              <span><i class="wf-dot" style="background:hsl(196,55%,36%);"></i>CIL</span>
              <span><i class="wf-dot" style="background:hsl(36,76%,44%);"></i>S38 Vetting, Commuted &amp; Bond</span>
              <span><i class="wf-dot" style="background:hsl(16,68%,48%);"></i>S278 Off-Site Works</span>
              <span><i class="wf-dot" style="background:hsl(94,42%,38%);"></i>2026 BNG</span>
            </div>
          </div>

          <p id="empirical-council-summary" style="font-size:13px;color:var(--ink-secondary);background:var(--bg-paper);padding:12px 14px;border-radius:var(--radius-sm);border:1px solid var(--hairline);margin:0 0 18px;"></p>

          <!-- Gated Board & Lender Pre-Acquisition Dossier -->
          <div class="dossier-gate" id="dossier-gate">
            <div class="dossier-locked-blur" style="padding:20px;">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px;">
                <h3 style="margin:0;font-size:15px;">2. Itemized Pre-Acquisition Liability Schedule &amp; Lender Stress Grid</h3>
                <div style="display:flex;gap:8px;" class="no-print">
                  <button type="button" class="btn btn-secondary btn-sm" id="btn-export-csv">Download CSV Schedule</button>
                  <button type="button" class="btn btn-primary btn-sm" id="btn-print-dossier">Export A4 PDF Dossier</button>
                </div>
              </div>

              <div class="data-table-wrap">
                <table class="data-table">
                  <thead>
                    <tr>
                      <th>Statutory Head of Cost &amp; Legal Basis</th>
                      <th>Engineering / Schedule Basis</th>
                      <th class="num">Estimated Liability</th>
                    </tr>
                  </thead>
                  <tbody id="schedule-tbody"></tbody>
                </table>
              </div>

              <h4 style="margin:22px 0 10px;font-size:14px;">Residual Land Bid Sensitivity Matrix (±10% GDV vs ±10% Build Cost, Q3 2026 OPI)</h4>
              <div class="data-table-wrap">
                <table class="data-table">
                  <thead>
                    <tr>
                      <th>GDV Scenario</th>
                      <th class="num">-10% Build Cost</th>
                      <th class="num">Base Build Cost</th>
                      <th class="num">+10% Build Cost</th>
                    </tr>
                  </thead>
                  <tbody id="sensitivity-tbody"></tbody>
                </table>
              </div>
            </div>

            <div class="dossier-overlay no-print">
              <div class="unlock-card">
                <span class="tag tag-emerald">Instant Digital Fulfillment · UK B2B</span>
                <h3 style="margin:10px 0 6px;font-family:var(--font-serif);font-size:26px;font-weight:400;">
                  Unlock Full Itemized Dossier, Lender Sensitivity Matrix &amp; A4 PDF/CSV Export
                </h3>
                <p style="font-size:13.5px;color:var(--ink-secondary);margin:0 0 16px;">
                  Replace weeks of manual council fee searches with a client- and credit-committee-ready statutory breakdown:
                  S38 vetting &amp; commuted sums, APC cash vs surety bond savings, S278 allowances, ±10% RLV stress matrix, and CSV/PDF export.
                </p>
                <div style="display:flex;gap:10px;flex-wrap:wrap;">
                  <button type="button" class="btn btn-primary" data-checkout-tier="single" id="btn-unlock-single">
                    Unlock Single-Site Dossier — £39
                  </button>
                  <button type="button" class="btn btn-secondary" data-checkout-tier="pro" id="btn-unlock-pro">
                    Practice Unlimited — £99/mo
                  </button>
                </div>
              </div>
            </div>
          </div>

        </div>
      </div>
    </div>
  </section>

  <!-- Transparent B2B Pricing -->
  <section class="pricing-section" id="pricing">
    <div class="container">
      <p class="eyebrow-ledger">Transparent UK Business-to-Business Pricing</p>
      <h2 style="font-family:var(--font-serif);font-size:38px;font-weight:400;margin:0 0 8px;">
        Less than one-fifth the cost of a single manual council highway status enquiry.
      </h2>
      <p style="color:var(--ink-secondary);max-width:65ch;margin:0;">
        Exclusively supplied B2B to UK property developers, planning consultants, land agents, RICS surveyors, and commercial conveyancers.
      </p>

      <div class="pricing-grid">
        <div class="price-card">
          <div>
            <span class="tag tag-emerald">Open Access</span>
            <h3 style="margin:12px 0 4px;">Statutory Regime Lookup</h3>
            <div class="price-amount">£0</div>
            <div style="font-size:12.5px;color:var(--ink-muted);">Unlimited public open-data screening</div>
            <ul class="price-list">
              <li>Instant UK postcode → LPA &amp; Highway Authority resolution</li>
              <li>4-nation APC / s.38 / s.75 / s.76 statutory instrument check</li>
              <li>August 2026 <code>SI 2026/790</code> ≤0.20 ha BNG exemption check</li>
              <li>Browse all 394 council empirical MHCLG S106 registers</li>
            </ul>
          </div>
          <a href="#workbench-root" class="btn btn-secondary" id="price-btn-free">Use Free Lookup</a>
        </div>

        <div class="price-card featured">
          <div>
            <span class="tag tag-amber">Most Popular · Per Plot Bid</span>
            <h3 style="margin:12px 0 4px;">Single-Site Liability Dossier</h3>
            <div class="price-amount">£39 <span style="font-size:16px;font-family:var(--font-sans);color:var(--ink-muted);">one-off</span></div>
            <div style="font-size:12.5px;color:var(--ink-muted);">Net GBP (£0 VAT — below UK VAT threshold)</div>
            <ul class="price-list">
              <li>Full itemized S106, CIL, S38 vetting, commuted sum &amp; S278 schedule</li>
              <li>APC cash lockup vs 2.5% surety bond cost-of-capital comparison</li>
              <li>±10% GDV × Q3 2026 Build-Cost Residual Land Bid matrix</li>
              <li>Instant A4 Board/Lender PDF report &amp; Excel/CSV export</li>
            </ul>
          </div>
          <button type="button" class="btn btn-primary" data-checkout-tier="single" id="price-btn-single">Get Single-Site Dossier — £39</button>
        </div>

        <div class="price-card">
          <div>
            <span class="tag tag-emerald">Land Teams &amp; Consultancies</span>
            <h3 style="margin:12px 0 4px;">Practice Unlimited Pass</h3>
            <div class="price-amount">£99 <span style="font-size:16px;font-family:var(--font-sans);color:var(--ink-muted);">/ month</span></div>
            <div style="font-size:12.5px;color:var(--ink-muted);">Cancel anytime · Unlimited UK appraisals</div>
            <ul class="price-list">
              <li>Unlimited A4 PDF client &amp; credit-committee site dossiers</li>
              <li>Unlimited CSV appraisal schedules across all 394 authorities</li>
              <li>Weekly refreshed GOV.UK MHCLG Section 106 &amp; IFS links</li>
              <li>Multi-seat team licence for up to 10 surveyors / land buyers</li>
            </ul>
          </div>
          <button type="button" class="btn btn-secondary" data-checkout-tier="pro" id="price-btn-pro">Start Practice Pass — £99/mo</button>
        </div>
      </div>
    </div>
  </section>
</main>

<!-- B2B Checkout / Instant Unlock Modal -->
<div class="modal-backdrop" id="checkout-modal" role="dialog" aria-modal="true" aria-labelledby="modal-tier-title">
  <div class="modal-dialog">
    <div style="display:flex;justify-content:space-between;align-items:start;gap:12px;">
      <div>
        <span class="tag tag-emerald">UK B2B Commercial Supply</span>
        <h3 id="modal-tier-title" style="margin:8px 0 4px;font-size:20px;">Single-Site Pre-Acquisition Liability Dossier</h3>
        <div id="modal-tier-price" style="font-family:var(--font-mono);font-size:15px;font-weight:600;color:var(--ink-emerald);">£39 one-off</div>
      </div>
      <button type="button" class="btn btn-secondary btn-sm" id="btn-close-modal">Close</button>
    </div>

    <p style="font-size:13.5px;color:var(--ink-secondary);margin:14px 0;">
      <strong>Launch Evaluation / Instant Preview Active:</strong> Direct Stripe UK Payment Links can be bound in
      <code>config/commerce.json</code>. Confirm UK business capacity below to unlock the full interactive dossier, CSV export, and A4 PDF report immediately.
    </p>

    <label class="checkbox-line" for="chk-b2b-confirm" style="background:var(--bg-paper);padding:10px 12px;border-radius:var(--radius-sm);border:1px solid var(--hairline);">
      <input type="checkbox" id="chk-b2b-confirm" checked>
      <span>I confirm I am acting wholly or mainly in the course of a UK business (B2B) and acknowledge that outputs are factual open-data &amp; parametric engineering calculations, not legal or regulated financial advice.</span>
    </label>
    <div id="modal-error" style="display:none;color:var(--ink-crimson);font-size:12.5px;margin-top:8px;">
      Please confirm B2B business capacity and statutory terms to proceed.
    </div>

    <div style="margin-top:18px;display:flex;gap:10px;justify-content:flex-end;">
      <button type="button" class="btn btn-primary" id="btn-confirm-unlock">Unlock Dossier Immediately →</button>
    </div>
  </div>
</div>

{render_footer("", snapshot["generated_at_utc"])}
<script src="assets/app.js"></script>
</body>
</html>"""


def build_council_directory_page(snapshot: dict[str, Any], commerce: dict[str, Any]) -> str:
    base_url = commerce["base_url"].rstrip("/")
    cards_html = []
    for a in snapshot["authorities"]:
        s106_txt = (
            f"{a['mhclg_agreements_count']:,} deeds · {fmt_gbp(a['mhclg_total_contributions_gbp'])}"
            if a["mhclg_agreements_count"] > 0
            else f"Benchmark: {fmt_gbp(a['benchmark_s106_per_dwelling_gbp'])}/unit"
        )
        cards_html.append(f"""<a class="council-link-card" href="{esc(a['slug'])}/index.html" data-search="{esc((a['name'] + ' ' + a['ons_code'] + ' ' + a['nation'] + ' ' + a['region']).lower())}">
          <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;">
            <strong style="font-size:14px;">{esc(a['name'])}</strong>
            <span style="font-family:var(--font-mono);font-size:11px;color:var(--ink-muted);">{esc(a['ons_code'])}</span>
          </div>
          <div style="font-size:12px;color:var(--ink-secondary);margin-top:4px;">{esc(a['nation'])} · {esc(a['region'])}</div>
          <div style="font-family:var(--font-mono);font-size:11.5px;color:var(--ink-emerald);margin-top:6px;">{esc(s106_txt)}</div>
        </a>""")

    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>UK Local Planning &amp; Highway Authority S106, S38 &amp; APC Directory (394 Councils) | SectionScope UK</title>
  <meta name="description" content="Complete statutory directory of all 394 UK Local Planning &amp; Roads Authorities across England, Wales, Scotland &amp; Northern Ireland: Section 106 totals, APC s.220 regimes, S38/S278 &amp; IFS links.">
  <link rel="canonical" href="{base_url}/councils/">
  <link rel="stylesheet" href="../assets/styles.css">
</head>
<body>
{render_header("../")}
<main class="container" style="padding:40px 24px 64px;">
  <p class="eyebrow-ledger">Programmatic Open-Data Register · All Four UK Nations</p>
  <h1 class="editorial-title">394 UK Local Planning &amp; Highway Authority Statutory Profiles</h1>
  <p class="hero-lead">
    Select any council across England, Wales, Scotland, or Northern Ireland to inspect its street-security regime
    (Advance Payments Code <code>s.220</code>, Inner London <code>s.204(1)</code> exclusion, Scottish Road Bond <code>s.17</code>, or NI Private Streets <code>Art.&nbsp;24/32</code>),
    published MHCLG Section&nbsp;106 contributions, Infrastructure Funding Statements, and worked site liability examples.
  </p>

  <div style="max-width:480px;margin:20px 0;">
    <label class="field-label" for="dir-filter">Filter by Council Name, ONS Code, or UK Nation</label>
    <input type="text" id="dir-filter" placeholder="Type e.g. Arun, Westminster, Wychavon, Cardiff, Edinburgh, Belfast…">
  </div>

  <div class="council-grid" id="council-grid">
    {''.join(cards_html)}
  </div>
</main>
{render_footer("../", snapshot["generated_at_utc"])}
<script>
document.getElementById('dir-filter').addEventListener('input', function(e) {{
  var q = e.target.value.toLowerCase().trim();
  document.querySelectorAll('#council-grid .council-link-card').forEach(function(card) {{
    card.style.display = (!q || card.getAttribute('data-search').indexOf(q) !== -1) ? 'block' : 'none';
  }});
}});
</script>
</body>
</html>"""


def build_single_council_page(auth: dict[str, Any], generated_utc: str, commerce: dict[str, Any]) -> str:
    base_url = commerce["base_url"].rstrip("/")
    r = auth["regime"]
    sample_inp = SiteInputs(
        dwellings=12,
        total_gia_m2=1140.0,
        site_area_ha=0.42,
        has_priority_habitat=False,
        estate_road_length_m=95.0,
        carriageway_width_m=5.5,
        footway_width_m=2.0,
        s278_complexity="bellmouth",
        cil_rate_m2=float(auth["benchmark_cil_m2_gbp"]),
        s106_per_dwelling_gbp=float(auth["benchmark_s106_per_dwelling_gbp"]),
        gdv_total_gbp=float(1140 * auth["benchmark_build_cost_m2_gbp"] * 1.95),
        build_cost_m2_gbp=float(auth["benchmark_build_cost_m2_gbp"]),
        apc_applies=bool(r["apc_applies"]),
        bng_mandatory_10pct=bool(r["bng_mandatory_10pct"]),
        vetting_fee_pct=float(r["vetting_fee_pct"]),
        commuted_sum_pct=float(r["commuted_sum_pct"]),
    )
    ex = evaluate_site_liability(sample_inp)

    purposes_html = ""
    if auth["top_purposes"]:
        rows = "".join(
            f"<tr><td>{esc(p['purpose'].replace('-', ' ').title())}</td><td class='num'>{fmt_gbp(p['total_gbp'])}</td></tr>"
            for p in auth["top_purposes"]
        )
        purposes_html = f"""<h3 style="margin:24px 0 10px;font-size:16px;">Published MHCLG Developer Contribution Breakdown</h3>
        <div class="data-table-wrap"><table class="data-table"><thead><tr><th>Contribution Purpose</th><th class="num">Logged Monetary Total</th></tr></thead><tbody>{rows}</tbody></table></div>"""

    deeds_html = ""
    if auth["sample_agreements"]:
        d_parts = []
        for d in auth["sample_agreements"]:
            doc_url = d.get("document_url") or ""
            link_cell = (
                f'<a href="{esc(doc_url)}" target="_blank" rel="noopener">Source Register ↗</a>'
                if doc_url.startswith("http")
                else "—"
            )
            d_parts.append(
                f"<tr><td style='font-family:var(--font-mono);font-size:12px;'>{esc(d['reference'])}</td>"
                f"<td>{esc(d['planning_application'] or '—')}</td>"
                f"<td>{esc(d['start_date'] or '—')}</td>"
                f"<td>{link_cell}</td></tr>"
            )
        drows = "".join(d_parts)
        deeds_html = f"""<h3 style="margin:24px 0 10px;font-size:16px;">Recent Official Developer Agreement References (OGL v3.0)</h3>
        <div class="data-table-wrap"><table class="data-table"><thead><tr><th>Agreement Ref</th><th>Planning Ref</th><th>Date</th><th>Council Link</th></tr></thead><tbody>{drows}</tbody></table></div>"""

    ifs_html = ""
    if auth["ifs_statements"]:
        items = "".join(
            f"<li><a href='{esc(i['document_url'])}' target='_blank' rel='noopener'>Official Infrastructure Funding Statement ({esc(i['period_end'] or i['entry_date'] or 'Published')}) ↗</a></li>"
            for i in auth["ifs_statements"]
        )
        ifs_html = f"<h3 style='margin:24px 0 8px;font-size:16px;'>Published Infrastructure Funding Statements (IFS)</h3><ul style='padding-left:18px;'>{items}</ul>"

    faq_ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": f"Does the Advance Payments Code (APC) apply in {auth['name']}?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"{r['security_regime_name']} governed by {r['street_security_statute']}. {r['highway_tier_note']}",
                },
            },
            {
                "@type": "Question",
                "name": f"What Biodiversity Net Gain (BNG) rule applies to small sites in {auth['name']} in 2026?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": r["bng_regime"],
                },
            },
        ],
    })

    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(auth['name'])} — Section 106, Section 38/278, APC Bond &amp; 2026 BNG Guide | SectionScope UK</title>
  <meta name="description" content="Pre-acquisition statutory liability profile for {esc(auth['name'])} ({esc(auth['ons_code'])}): {esc(r['security_regime_name'])}, S38/S278 bond &amp; vetting fees, MHCLG Section 106 obligations, and 2026 BNG rules.">
  <link rel="canonical" href="{base_url}/councils/{esc(auth['slug'])}/">
  <link rel="stylesheet" href="../../assets/styles.css">
  <script type="application/ld+json">{faq_ld}</script>
</head>
<body>
{render_header("../../")}
<main class="container" style="padding:38px 24px 64px;">
  <nav style="font-size:12.5px;color:var(--ink-muted);margin-bottom:14px;">
    <a href="../../index.html">SectionScope UK</a> / <a href="../index.html">UK Authorities</a> / <span>{esc(auth['name'])}</span>
  </nav>

  <p class="eyebrow-ledger">{esc(auth['nation'])} · {esc(auth['region'])} · ONS {esc(auth['ons_code'] or ' Statutory Authority')}</p>
  <h1 class="editorial-title">{esc(auth['name'])}: Section&nbsp;106, Section&nbsp;38/278 &amp; Street-Security Profile</h1>
  <p class="hero-lead">
    Statutory pre-acquisition screening guide for residential &amp; mixed-use development sites in <strong>{esc(auth['name'])}</strong>.
    Run a custom plot calculation or export a board-ready A4 PDF liability dossier directly in the interactive workbench.
  </p>

  <div style="margin-bottom:28px;display:flex;gap:12px;flex-wrap:wrap;">
    <a class="btn btn-primary" href="../../index.html?authority={esc(auth['slug'])}" id="cta-open-council-workbench">
      Open {esc(auth['name'])} in Appraisal Workbench →
    </a>
    <a class="btn btn-secondary" href="../index.html">All 394 UK Authorities</a>
  </div>

  <div class="kpi-banner">
    <div class="kpi-box">
      <span class="kpi-box-label">Published MHCLG S106 Deeds</span>
      <span class="kpi-box-val">{auth['mhclg_agreements_count']:,}</span>
      <span class="kpi-box-sub">{'Central GOV.UK OGL feed' if auth['mhclg_agreements_count'] else 'Assessed via council IFS / register'}</span>
    </div>
    <div class="kpi-box">
      <span class="kpi-box-label">Logged Monetary Contributions</span>
      <span class="kpi-box-val">{fmt_gbp(auth['mhclg_total_contributions_gbp'])}</span>
      <span class="kpi-box-sub">{auth['mhclg_monetary_contributions_count']:,} itemized schedules</span>
    </div>
    <div class="kpi-box highlight">
      <span class="kpi-box-label">12-Unit Benchmark Liability</span>
      <span class="kpi-box-val">{fmt_gbp(ex['total_statutory_infrastructure_gbp'])}</span>
      <span class="kpi-box-sub">Includes S106, CIL, S38, S278 &amp; 2026 BNG</span>
    </div>
  </div>

  <div class="panel" style="margin-bottom:24px;">
    <div class="panel-header">
      <h2 class="panel-title">Statutory Street-Security, Highway Adoption &amp; 2026 BNG Regime</h2>
      <span class="tag {'tag-amber' if r['apc_applies'] else 'tag-emerald'}">{esc(r['security_regime_name'])}</span>
    </div>
    <div class="panel-body">
      <dl class="regime-dl">
        <dt>Primary Street Security</dt>
        <dd>{esc(r['street_security_statute'])}</dd>
        <dt>Adoption &amp; Bond Mechanism</dt>
        <dd>{esc(r['adoption_instrument'])}</dd>
        <dt>Existing Highway Works</dt>
        <dd>{esc(r['offsite_works_instrument'])}</dd>
        <dt>Planning Obligations</dt>
        <dd>{esc(r['planning_obligation_instrument'])}</dd>
        <dt>Authority Tier Split</dt>
        <dd>{esc(r['highway_tier_note'])}</dd>
        <dt>2026 Biodiversity Net Gain</dt>
        <dd>{esc(r['bng_regime'])}</dd>
      </dl>
      {purposes_html}
      {deeds_html}
      {ifs_html}
    </div>
  </div>

  <div class="panel">
    <div class="panel-header">
      <h2 class="panel-title">Worked Pre-Acquisition Reference Screen (12 Dwellings · 0.42 ha · 95m New Estate Road)</h2>
    </div>
    <div class="panel-body">
      <div class="data-table-wrap">
        <table class="data-table">
          <thead>
            <tr><th>Head of Statutory Deduction</th><th class="num">Illustrative Allowance</th></tr>
          </thead>
          <tbody>
            <tr><td>APC / S38 Street Works Bond Principal Security (110% of {fmt_gbp(ex['adoptable_road_works_gbp'])} works)</td><td class="num">{fmt_gbp(ex['apc_or_s38_bond_principal_gbp'])}</td></tr>
            <tr><td>S38 Technical Vetting, Legal &amp; Site Inspection Fees</td><td class="num">{fmt_gbp(ex['s38_vetting_inspection_fee_gbp'])}</td></tr>
            <tr><td>Highway Commuted Maintenance Sum</td><td class="num">{fmt_gbp(ex['s38_commuted_maintenance_gbp'])}</td></tr>
            <tr><td>Off-Site S278 Bellmouth Access Works &amp; Vetting Allowance</td><td class="num">{fmt_gbp(ex['s278_works_gbp'] + ex['s278_fees_and_commuted_gbp'])}</td></tr>
            <tr><td>Illustrative Section 106 / s.75 Contribution (12 × {fmt_gbp(auth['benchmark_s106_per_dwelling_gbp'])})</td><td class="num">{fmt_gbp(ex['s106_total_gbp'])}</td></tr>
            <tr><td>Illustrative CIL Liability (1,140 m² × £{auth['benchmark_cil_m2_gbp']}/m²)</td><td class="num">{fmt_gbp(ex['cil_total_gbp'])}</td></tr>
            <tr><td>2026 Biodiversity Net Gain Allowance (0.42 ha)</td><td class="num">{fmt_gbp(ex['bng_estimated_cost_gbp'])}</td></tr>
            <tr class="total-row"><td>Total Direct Statutory Infrastructure Deductions</td><td class="num">{fmt_gbp(ex['total_statutory_infrastructure_gbp'])}</td></tr>
          </tbody>
        </table>
      </div>
      <div style="margin-top:18px;">
        <a class="btn btn-primary" href="../../index.html?authority={esc(auth['slug'])}">Customise Site Inputs &amp; Export PDF Dossier →</a>
      </div>
    </div>
  </div>
</main>
{render_footer("../../", generated_utc)}
</body>
</html>"""


def build_legal_page(title: str, slug: str, body_html: str, generated_utc: str, commerce: dict[str, Any]) -> str:
    base_url = commerce["base_url"].rstrip("/")
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)} | SectionScope UK</title>
  <meta name="description" content="{esc(title)} for SectionScope UK B2B statutory infrastructure and developer obligation intelligence.">
  <link rel="canonical" href="{base_url}/legal/{esc(slug)}.html">
  <link rel="stylesheet" href="../assets/styles.css">
</head>
<body>
{render_header("../")}
<main class="container" style="padding:44px 24px 68px;max-width:860px;">
  <p class="eyebrow-ledger">Governance, Licensing &amp; UK Statutory Compliance</p>
  <h1 class="editorial-title">{esc(title)}</h1>
  <div class="panel">
    <div class="panel-body" style="line-height:1.75;">
      {body_html}
    </div>
  </div>
</main>
{render_footer("../", generated_utc)}
</body>
</html>"""


def compile_site(use_cached_snapshot: bool = True) -> dict[str, Any]:
    snapshot_path = ROOT / "data" / "ogl_snapshot.json"
    if use_cached_snapshot and snapshot_path.exists():
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    else:
        snapshot = harvest_all_authorities(snapshot_path)

    commerce = json.loads((ROOT / "config" / "commerce.json").read_text(encoding="utf-8"))
    dist = ROOT / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    (dist / "assets" / "data").mkdir(parents=True, exist_ok=True)
    (dist / "councils").mkdir(parents=True, exist_ok=True)
    (dist / "legal").mkdir(parents=True, exist_ok=True)

    # Copy CSS & JS
    shutil.copy2(ROOT / "web" / "assets" / "styles.css", dist / "assets" / "styles.css")
    shutil.copy2(ROOT / "web" / "assets" / "app.js", dist / "assets" / "app.js")

    # Write compact client JSON
    compact_authorities = [
        {
            "slug": a["slug"],
            "name": a["name"],
            "ons_code": a["ons_code"],
            "nation": a["nation"],
            "region": a["region"],
            "mhclg_agreements_count": a["mhclg_agreements_count"],
            "mhclg_monetary_contributions_count": a["mhclg_monetary_contributions_count"],
            "mhclg_total_contributions_gbp": a["mhclg_total_contributions_gbp"],
            "mhclg_affordable_units_logged": a["mhclg_affordable_units_logged"],
            "benchmark_s106_per_dwelling_gbp": a["benchmark_s106_per_dwelling_gbp"],
            "benchmark_cil_m2_gbp": a["benchmark_cil_m2_gbp"],
            "benchmark_build_cost_m2_gbp": a["benchmark_build_cost_m2_gbp"],
            "regime": a["regime"],
        }
        for a in snapshot["authorities"]
    ]
    (dist / "assets" / "data" / "authorities.json").write_text(
        json.dumps(compact_authorities, separators=(",", ":")), encoding="utf-8"
    )
    (dist / "assets" / "data" / "commerce.json").write_text(
        json.dumps(commerce, indent=2), encoding="utf-8"
    )

    # Build Home & Directory
    (dist / "index.html").write_text(build_home_page(snapshot, commerce), encoding="utf-8")
    (dist / "councils" / "index.html").write_text(
        build_council_directory_page(snapshot, commerce), encoding="utf-8"
    )

    # Build 394 Council SEO Pages
    base_url = commerce["base_url"].rstrip("/")
    sitemap_urls = [
        f"{base_url}/",
        f"{base_url}/councils/",
        f"{base_url}/legal/methodology.html",
        f"{base_url}/legal/terms.html",
        f"{base_url}/legal/privacy.html",
    ]
    for auth in snapshot["authorities"]:
        cdir = dist / "councils" / auth["slug"]
        cdir.mkdir(parents=True, exist_ok=True)
        (cdir / "index.html").write_text(
            build_single_council_page(auth, snapshot["generated_at_utc"], commerce),
            encoding="utf-8",
        )
        sitemap_urls.append(f"{base_url}/councils/{auth['slug']}/")

    # Legal & Methodology Pages
    methodology_body = """
      <h2>1. Open Government Licence v3.0 (OGL v3.0) Data Provenance</h2>
      <p>SectionScope UK ingests exclusively public-sector open datasets licensed for commercial reuse under the
      <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>:</p>
      <ul>
        <li><strong>MHCLG Planning Data (<code>files.planning.data.gov.uk</code>):</strong> Official <code>local-authority</code>, <code>developer-agreement</code>, <code>developer-agreement-contribution</code>, and <code>infrastructure-funding-statement</code> registers.</li>
        <li><strong>UK Primary &amp; Secondary Legislation (<code>legislation.gov.uk</code>):</strong> Highways Act 1980 (ss.38, 204, 219–225, 278 &amp; Sch. 15), Town and Country Planning Act 1990 (s.106), Planning Act 2008 (Part 11 CIL), Environment Act 2021 (Sch. 7A) &amp; Biodiversity Net Gain small-site exemption amendment (<code>SI 2026/790</code> effective 6 August 2026), Roads (Scotland) Act 1984 (ss.17, 21, 48, 56), Town and Country Planning (Scotland) Act 1997 (s.75), Private Streets (Northern Ireland) Order 1980 (Arts. 24, 32), and Planning Act (NI) 2011 (s.76).</li>
        <li><strong>ONS Open Geography &amp; Postcodes.io:</strong> Administrative district and county spatial boundary codes.</li>
      </ul>
      <h2>2. Parametric Engineering &amp; Residual Land Value Assumptions</h2>
      <p>Default Q3 2026 residential build costs reflect regional ONS Construction Output Price Index movements. Adoptable street-works security estimates combine carriageway (£195/m²), footway (£115/m²), and linear drainage/kerbing/lighting (£410/m) plus a 10% highway bond contingency. All parameters are editable by the user to match site-specific bills of quantities and council CIL charging schedules.</p>
    """
    terms_body = """
      <h2>1. Business-to-Business (B2B) Scope Only</h2>
      <p>SectionScope UK supplies digital data intelligence and parametric spreadsheet/PDF calculation tools exclusively to business customers (property developers, planning consultancies, surveyors, land agents, and legal/finance practices) acting wholly or mainly in the course of business in the United Kingdom.</p>
      <h2>2. Regulatory Boundary (Legal Services Act 2007, FSMA 2000 &amp; RICS)</h2>
      <p>Outputs generated by SectionScope UK are automated mathematical computations and public-register data aggregations. They do <strong>not</strong> constitute:</p>
      <ul>
        <li>Reserved legal activities or legal advice under the Legal Services Act 2007;</li>
        <li>Regulated financial, investment, or credit advice under the Financial Services and Markets Act 2000 (FCA); or</li>
        <li>A formal RICS Red Book valuation.</li>
      </ul>
      <h2>3. Pricing, Fulfilment &amp; VAT</h2>
      <p>All fees are quoted in Pounds Sterling (GBP). Digital dossiers and CSV exports are delivered instantaneously upon checkout completion. Below the UK £90,000 rolling 12-month registration threshold under the Value Added Tax Act 1994, no VAT is added.</p>
    """
    privacy_body = """
      <h2>1. Zero Personal Data Harvesting (UK GDPR Clean-Room Design)</h2>
      <p>Unlike planning scrapers that republish private applicant names, home addresses, or signatures, SectionScope UK processes <strong>zero personal data</strong> from planning registers. Only council-level aggregate statistics, statutory references, and corporate/public authority URLs are indexed.</p>
      <h2>2. Cookie-Free Operation (PECR 2003 Compliance)</h2>
      <p>This web application sets <strong>zero tracking, advertising, or third-party analytics cookies</strong> under Regulation 6 of the Privacy and Electronic Communications (EC Directive) Regulations 2003. Transient unlock state uses strictly necessary browser <code>sessionStorage</code> cleared automatically when your tab closes.</p>
      <h2>3. Payment Processing</h2>
      <p>Where paid checkout is completed via Stripe Payments UK Ltd (FCA-authorised Electronic Money Institution), billing details are processed directly by Stripe as independent controller/processor under UK GDPR Article 6(1)(b) (contract performance) and legal accounting retention duties (HMRC 6-year record rule).</p>
    """

    (dist / "legal" / "methodology.html").write_text(
        build_legal_page("Statutory Methodology & OGL v3.0 Attribution", "methodology", methodology_body, snapshot["generated_at_utc"], commerce),
        encoding="utf-8",
    )
    (dist / "legal" / "terms.html").write_text(
        build_legal_page("UK B2B Terms of Supply & Regulatory Notice", "terms", terms_body, snapshot["generated_at_utc"], commerce),
        encoding="utf-8",
    )
    (dist / "legal" / "privacy.html").write_text(
        build_legal_page("UK GDPR & Cookie-Free Privacy Notice", "privacy", privacy_body, snapshot["generated_at_utc"], commerce),
        encoding="utf-8",
    )

    # Sitemap & robots.txt & .nojekyll
    today_iso = snapshot["generated_at_utc"][:10]
    xml_items = "\n".join(
        f"  <url><loc>{esc(u)}</loc><lastmod>{today_iso}</lastmod></url>"
        for u in sitemap_urls
    )
    (dist / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{xml_items}\n</urlset>\n',
        encoding="utf-8",
    )
    (dist / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {base_url}/sitemap.xml\n", encoding="utf-8"
    )
    (dist / ".nojekyll").write_text("", encoding="utf-8")

    return {"pages_built": len(sitemap_urls), "dist": str(dist)}


if __name__ == "__main__":
    summary = compile_site(use_cached_snapshot=True)
    print(json.dumps(summary, indent=2))
