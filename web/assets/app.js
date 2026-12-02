/* SectionScope UK — Interactive 4-Nation Statutory Liability & RLV Workbench */
(function () {
  "use strict";

  const S278_COSTS = {
    none: 0,
    bellmouth: 48000,
    ghost_island: 165000,
    signalised: 385000,
  };

  let AUTHORITIES = [];
  let COMMERCE = {};
  let selectedAuthority = null;
  let lastResult = null;
  let resolvedCountyName = "";
  let resolvedPostcodeLabel = "";

  const fmtGBP = (n) => {
    const sign = n < 0 ? "-" : "";
    return sign + "£" + Math.round(Math.abs(n)).toLocaleString("en-GB");
  };

  function calcNonResSDLT(landPrice) {
    if (landPrice <= 150000) return 0;
    if (landPrice <= 250000) return (landPrice - 150000) * 0.02;
    return 2000 + (landPrice - 250000) * 0.05;
  }

  function evaluateSite(inp) {
    const cwArea = Math.max(0, inp.roadLengthM * inp.carriagewayWidthM);
    const fwArea = Math.max(0, inp.roadLengthM * inp.footwayWidthM);
    const adoptableRoadWorks =
      cwArea * 195 + fwArea * 115 + Math.max(0, inp.roadLengthM) * 410;

    const bondPrincipal = inp.roadLengthM > 0 ? adoptableRoadWorks * 1.1 : 0;
    const s38VettingFee =
      inp.roadLengthM > 0
        ? Math.max(2500, adoptableRoadWorks * inp.vettingFeePct) + 3500
        : 0;
    const s38Commuted = adoptableRoadWorks * inp.commutedSumPct;
    const suretyAnnualPremium = bondPrincipal * 0.025;
    const cashOpportunityCost =
      bondPrincipal * inp.financeRatePa * (inp.programmeMonths / 12);
    const suretyProgrammeCost =
      suretyAnnualPremium * (inp.programmeMonths / 12);
    const cashVsSuretySaving = Math.max(
      0,
      cashOpportunityCost - suretyProgrammeCost
    );

    const s278Works = S278_COSTS[inp.s278Complexity] || 0;
    const s278Fees = s278Works * 0.16 + (s278Works > 0 ? 3000 : 0);

    const s106Total = Math.max(0, inp.dwellings) * Math.max(0, inp.s106PerUnit);
    const cilTotal = Math.max(0, inp.giaM2) * Math.max(0, inp.cilRateM2);

    const bngExemptSmall =
      inp.bngMandatory10Pct && inp.siteAreaHa <= 0.2 && !inp.hasPriorityHabitat;
    let bngStatus = "";
    let bngCost = 0;
    if (!inp.bngMandatory10Pct) {
      bngStatus = "Devolved Biodiversity Policy (Non-Sch. 7A)";
      bngCost = Math.max(1800, inp.siteAreaHa * 6500);
    } else if (bngExemptSmall) {
      bngStatus = "EXEMPT — SI 2026/790 (≤0.20 ha & no priority habitat)";
      bngCost = 0;
    } else {
      bngStatus = "MANDATORY 10% BNG + 30-Yr S106/Covenant Management";
      bngCost = 3200 + Math.max(0.1, inp.siteAreaHa) * 11500;
    }

    const totalStatutory =
      s38VettingFee +
      s38Commuted +
      suretyAnnualPremium +
      s278Works +
      s278Fees +
      s106Total +
      cilTotal +
      bngCost;

    function computeRLV(gdv, buildM2) {
      const baseBuild = inp.giaM2 * buildM2;
      const externals = baseBuild * 0.1 + adoptableRoadWorks;
      const profFees = (baseBuild + externals) * 0.1;
      const contingency = (baseBuild + externals) * 0.05;
      const salesLegal = gdv * 0.03;
      const targetProfit = gdv * inp.targetProfitPct;
      const buildFinance =
        (baseBuild + externals + profFees + contingency + totalStatutory) *
        0.55 *
        inp.financeRatePa *
        (inp.programmeMonths / 12);

      const grossResidual =
        gdv -
        baseBuild -
        externals -
        profFees -
        contingency -
        totalStatutory -
        salesLegal -
        targetProfit -
        buildFinance;

      if (grossResidual <= 0) {
        return { bid: grossResidual, sdlt: 0, baseBuild, externals, profFees, contingency, buildFinance, targetProfit };
      }

      let bid = grossResidual * 0.88;
      for (let i = 0; i < 12; i++) {
        const sdlt = calcNonResSDLT(Math.max(0, bid));
        const acq = Math.max(0, bid) * 0.0175;
        const landFin =
          Math.max(0, bid + sdlt + acq) *
          inp.financeRatePa *
          (inp.programmeMonths / 12);
        bid = grossResidual - sdlt - acq - landFin;
      }
      const finalSdlt = calcNonResSDLT(Math.max(0, bid));
      return { bid, sdlt: finalSdlt, baseBuild, externals, profFees, contingency, buildFinance, targetProfit };
    }

    const baseRLV = computeRLV(inp.gdvTotal, inp.buildCostM2);
    const grid = [-0.1, -0.05, 0, 0.05, 0.1].map((gDelta) => ({
      gdvPct: Math.round(gDelta * 100),
      cells: [-0.1, 0, 0.1].map((cDelta) => ({
        costPct: Math.round(cDelta * 100),
        bid: computeRLV(
          inp.gdvTotal * (1 + gDelta),
          inp.buildCostM2 * (1 + cDelta)
        ).bid,
      })),
    }));

    return {
      adoptableRoadWorks,
      bondPrincipal,
      s38VettingFee,
      s38Commuted,
      suretyAnnualPremium,
      cashOpportunityCost,
      cashVsSuretySaving,
      s278Works,
      s278Fees,
      s106Total,
      cilTotal,
      bngExemptSmall,
      bngStatus,
      bngCost,
      totalStatutory,
      statutoryPctGdv: inp.gdvTotal > 0 ? (totalStatutory / inp.gdvTotal) * 100 : 0,
      maxLandBid: baseRLV.bid,
      sdlt: baseRLV.sdlt,
      baseBuild: baseRLV.baseBuild,
      externals: baseRLV.externals,
      profFees: baseRLV.profFees,
      contingency: baseRLV.contingency,
      buildFinance: baseRLV.buildFinance,
      targetProfit: baseRLV.targetProfit,
      grid,
    };
  }

  function getEl(id) {
    return document.getElementById(id);
  }

  function readInputs() {
    const reg = (selectedAuthority && selectedAuthority.regime) || {
      apc_applies: true,
      bng_mandatory_10pct: true,
      vetting_fee_pct: 0.09,
      commuted_sum_pct: 0.085,
    };
    return {
      dwellings: parseFloat(getEl("inp-dwellings").value) || 0,
      giaM2: parseFloat(getEl("inp-gia").value) || 0,
      siteAreaHa: parseFloat(getEl("inp-area-ha").value) || 0,
      hasPriorityHabitat: !!getEl("inp-priority-hab").checked,
      roadLengthM: parseFloat(getEl("inp-road-len").value) || 0,
      carriagewayWidthM: parseFloat(getEl("inp-cw-width").value) || 5.5,
      footwayWidthM: parseFloat(getEl("inp-fw-width").value) || 2.0,
      s278Complexity: getEl("inp-s278").value || "bellmouth",
      cilRateM2: parseFloat(getEl("inp-cil").value) || 0,
      s106PerUnit: parseFloat(getEl("inp-s106").value) || 0,
      gdvTotal: parseFloat(getEl("inp-gdv").value) || 0,
      buildCostM2: parseFloat(getEl("inp-build-cost").value) || 2050,
      targetProfitPct: (parseFloat(getEl("inp-profit-pct").value) || 20) / 100,
      financeRatePa: 0.07,
      programmeMonths: 18,
      apcApplies: reg.apc_applies,
      bngMandatory10Pct: reg.bng_mandatory_10pct,
      vettingFeePct: reg.vetting_fee_pct,
      commutedSumPct: reg.commuted_sum_pct,
    };
  }

  function applyAuthorityDefaults(auth) {
    if (!auth) return;
    selectedAuthority = auth;
    getEl("inp-s106").value = Math.round(auth.benchmark_s106_per_dwelling_gbp || 8500);
    getEl("inp-cil").value = Math.round(auth.benchmark_cil_m2_gbp || 0);
    getEl("inp-build-cost").value = Math.round(auth.benchmark_build_cost_m2_gbp || 2050);
    renderAll();
  }

  function renderAll() {
    if (!getEl("workbench-root")) return;
    const inp = readInputs();
    const res = evaluateSite(inp);
    lastResult = { inp, res, authority: selectedAuthority };

    // Top KPIs
    getEl("kpi-statutory-total").textContent = fmtGBP(res.totalStatutory);
    getEl("kpi-statutory-sub").textContent = `${res.statutoryPctGdv.toFixed(1)}% of Gross Development Value`;
    getEl("kpi-bond-principal").textContent = fmtGBP(res.bondPrincipal);
    getEl("kpi-bond-sub").textContent =
      selectedAuthority && !selectedAuthority.regime.apc_applies
        ? "Inner London s.204(1): Borough S38 Bond"
        : `Surety est. ${fmtGBP(res.suretyAnnualPremium)}/yr vs 100% APC cash`;
    getEl("kpi-max-bid").textContent = fmtGBP(res.maxLandBid);
    getEl("kpi-max-bid").style.color =
      res.maxLandBid < 0 ? "var(--ink-crimson)" : "var(--ink-emerald)";
    getEl("kpi-max-bid-sub").textContent =
      res.maxLandBid > 0
        ? `Net of ${fmtGBP(res.sdlt)} non-res SDLT & ${(inp.targetProfitPct * 100).toFixed(0)}% margin`
        : "Scheme unviable at current build/obligation load";

    // Regime Banner
    if (selectedAuthority) {
      const r = selectedAuthority.regime;
      getEl("out-auth-name").textContent = selectedAuthority.name;
      getEl("out-auth-meta").textContent = [
        selectedAuthority.ons_code,
        selectedAuthority.nation,
        resolvedCountyName ? `Highway County: ${resolvedCountyName}` : null,
        resolvedPostcodeLabel ? `Postcode: ${resolvedPostcodeLabel}` : null,
      ]
        .filter(Boolean)
        .join(" · ");

      const apcBadge = getEl("out-apc-badge");
      apcBadge.textContent = r.apc_applies
        ? r.security_regime_name
        : "Inner London APC Excluded (s.204(1))";
      apcBadge.className = r.apc_applies ? "tag tag-amber" : "tag tag-emerald";

      getEl("out-statute").textContent = r.street_security_statute;
      getEl("out-adoption").textContent = r.adoption_instrument;
      getEl("out-s278-inst").textContent = r.offsite_works_instrument;
      getEl("out-tier-note").textContent = r.highway_tier_note;
      getEl("out-bng-status").innerHTML = res.bngExemptSmall
        ? `<span class="tag tag-emerald">${res.bngStatus}</span>`
        : `<span class="tag tag-amber">${res.bngStatus} (${fmtGBP(res.bngCost)})</span>`;

      const councilLink = getEl("out-council-profile-link");
      if (councilLink) {
        councilLink.href = `councils/${selectedAuthority.slug}/index.html`;
        councilLink.textContent = `View ${selectedAuthority.name} Statutory Profile →`;
      }
    }

    // Waterfall segments
    const total = Math.max(1, res.totalStatutory);
    const s38Bucket = res.s38VettingFee + res.s38Commuted + res.suretyAnnualPremium;
    const s278Bucket = res.s278Works + res.s278Fees;
    getEl("wf-s106").style.width = `${(res.s106Total / total) * 100}%`;
    getEl("wf-cil").style.width = `${(res.cilTotal / total) * 100}%`;
    getEl("wf-s38").style.width = `${(s38Bucket / total) * 100}%`;
    getEl("wf-s278").style.width = `${(s278Bucket / total) * 100}%`;
    getEl("wf-bng").style.width = `${(res.bngCost / total) * 100}%`;

    // Schedule rows inside dossier
    const rows = [
      [
        "Section 106 Planning Obligations",
        selectedAuthority ? selectedAuthority.regime.planning_obligation_instrument : "TCPA 1990 s.106",
        `${inp.dwellings} units × ${fmtGBP(inp.s106PerUnit)}`,
        res.s106Total,
      ],
      [
        "Community Infrastructure Levy (CIL)",
        "Planning Act 2008 Pt 11 / CIL Regs 2010 Reg 42(2)",
        `${inp.giaM2.toLocaleString("en-GB")} m² × £${inp.cilRateM2}/m²`,
        res.cilTotal,
      ],
      [
        "S38 / RCC Technical Vetting & Site Inspection Fee",
        selectedAuthority ? selectedAuthority.regime.adoption_instrument : "Highways Act 1980 s.38",
        `${(inp.vettingFeePct * 100).toFixed(1)}% of ${fmtGBP(res.adoptableRoadWorks)} road works + legal`,
        res.s38VettingFee,
      ],
      [
        "Highway Authority Commuted Maintenance Sum",
        "Highways Act 1980 s.38(6) / s.278(3)",
        `${(inp.commutedSumPct * 100).toFixed(1)}% future maintenance capitalised`,
        res.s38Commuted,
      ],
      [
        "APC / S38 Performance Surety Bond Annual Premium",
        `Replaces ${fmtGBP(res.bondPrincipal)} cash deposit lockup (saves ${fmtGBP(res.cashVsSuretySaving)} finance cost)`,
        "2.5% p.a. NHBC / ABI surety rate",
        res.suretyAnnualPremium,
      ],
      [
        "Off-Site Section 278 Highway Works & Fees",
        selectedAuthority ? selectedAuthority.regime.offsite_works_instrument : "Highways Act 1980 s.278",
        `Junction tier: ${inp.s278Complexity.replace("_", " ")} (+16% vetting/commuted)`,
        res.s278Works + res.s278Fees,
      ],
      [
        "Biodiversity Net Gain (2026 Statutory Basis)",
        res.bngExemptSmall ? "SI 2026/790 ≤0.20 ha Exemption" : "Environment Act 2021 Sch. 7A / Devolved",
        `${inp.siteAreaHa} ha site`,
        res.bngCost,
      ],
    ];

    const tbody = getEl("schedule-tbody");
    tbody.innerHTML = rows
      .map(
        (r) => `
      <tr>
        <td><strong>${r[0]}</strong><br><span style="font-size:12px;color:var(--ink-muted)">${r[1]}</span></td>
        <td style="font-size:12.5px;color:var(--ink-secondary)">${r[2]}</td>
        <td class="num">${fmtGBP(r[3])}</td>
      </tr>`
      )
      .join("") +
      `<tr class="total-row">
        <td colspan="2">Total Direct Statutory Infrastructure & Bond Deductions</td>
        <td class="num">${fmtGBP(res.totalStatutory)}</td>
      </tr>`;

    // Sensitivity Matrix
    const sensBody = getEl("sensitivity-tbody");
    sensBody.innerHTML = res.grid
      .map(
        (row) => `
      <tr>
        <td><strong>${row.gdvPct > 0 ? "+" : ""}${row.gdvPct}% GDV</strong> (${fmtGBP(inp.gdvTotal * (1 + row.gdvPct / 100))})</td>
        ${row.cells
          .map((c) => {
            const neg = c.bid < 0;
            const isBase = row.gdvPct === 0 && c.costPct === 0;
            return `<td class="num" style="${isBase ? "background:var(--bg-emerald-tint);font-weight:700;" : ""}${neg ? "color:var(--ink-crimson);" : ""}">${fmtGBP(c.bid)}</td>`;
          })
          .join("")}
      </tr>`
      )
      .join("");

    // Empirical MHCLG council block
    const empEl = getEl("empirical-council-summary");
    if (empEl && selectedAuthority) {
      if (selectedAuthority.mhclg_agreements_count > 0) {
        empEl.innerHTML = `Official MHCLG OGL v3.0 returns for <strong>${selectedAuthority.name}</strong> record <strong>${selectedAuthority.mhclg_agreements_count.toLocaleString("en-GB")}</strong> published developer agreements and <strong>${fmtGBP(selectedAuthority.mhclg_total_contributions_gbp)}</strong> across <strong>${selectedAuthority.mhclg_monetary_contributions_count.toLocaleString("en-GB")}</strong> itemized contribution schedules${selectedAuthority.mhclg_affordable_units_logged ? ` (plus ${selectedAuthority.mhclg_affordable_units_logged.toLocaleString("en-GB")} logged affordable-housing units)` : ""}.`;
      } else {
        empEl.innerHTML = `<strong>${selectedAuthority.name}</strong> (${selectedAuthority.nation}) currently publishes obligations via council committee reports / annual Infrastructure Funding Statements rather than central MHCLG CSV feeds; regional Q3 2026 viability benchmarks (${fmtGBP(selectedAuthority.benchmark_s106_per_dwelling_gbp)}/unit) are pre-loaded above and can be overridden with site-specific heads of terms.`;
      }
    }
  }

  async function lookupPostcode() {
    const raw = (getEl("inp-postcode").value || "").trim();
    const statusEl = getEl("postcode-status");
    if (!raw) {
      statusEl.textContent = "Enter a valid UK postcode (e.g. WR10 1AA, SW1A 1AA, CF10 1EP, EH1 1YZ).";
      return;
    }
    statusEl.textContent = "Resolving via Postcodes.io…";
    try {
      const clean = encodeURIComponent(raw.replace(/\s+/g, ""));
      const resp = await fetch(`https://api.postcodes.io/postcodes/${clean}`);
      if (!resp.ok) throw new Error("Postcode not found");
      const data = await resp.json();
      const r = data.result;
      const distCode = r.codes && r.codes.admin_district;
      resolvedCountyName = r.admin_county || "";
      resolvedPostcodeLabel = r.postcode || raw.toUpperCase();

      const match =
        AUTHORITIES.find((a) => a.ons_code === distCode) ||
        AUTHORITIES.find((a) =>
          a.name.toLowerCase().includes((r.admin_district || "").toLowerCase())
        );

      if (match) {
        getEl("inp-authority").value = match.slug;
        statusEl.textContent = `Resolved ${resolvedPostcodeLabel} → ${match.name}${resolvedCountyName ? ` (${resolvedCountyName} Highway Authority)` : ""}`;
        applyAuthorityDefaults(match);
      } else {
        statusEl.textContent = `Resolved ${resolvedPostcodeLabel} (${r.admin_district}); select matching LPA below.`;
      }
    } catch (err) {
      statusEl.textContent = "Postcode lookup unavailable or unrecognised — select Local Planning Authority directly below.";
    }
  }

  function setUnlocked(unlocked) {
    const gate = getEl("dossier-gate");
    if (!gate) return;
    if (unlocked) {
      gate.classList.add("dossier-unlocked");
      try {
        sessionStorage.setItem("sectionscope_dossier_unlocked", "1");
      } catch (_) {}
    }
  }

  function openCheckoutModal(tier) {
    const singleUrl = COMMERCE.stripe_single_pack_url;
    const proUrl = COMMERCE.stripe_pro_monthly_url;
    if (tier === "single" && singleUrl) {
      window.location.href = singleUrl;
      return;
    }
    if (tier === "pro" && proUrl) {
      window.location.href = proUrl;
      return;
    }
    const modal = getEl("checkout-modal");
    const titleEl = getEl("modal-tier-title");
    const priceEl = getEl("modal-tier-price");
    if (tier === "pro") {
      titleEl.textContent = "Practice Unlimited Pass (UK B2B)";
      priceEl.textContent = "£99 / month (net, £0 VAT)";
    } else {
      titleEl.textContent = "Single-Site Pre-Acquisition Liability Dossier";
      priceEl.textContent = "£39 one-off (net, £0 VAT)";
    }
    modal.classList.add("open");
  }

  function exportCSV() {
    if (!lastResult) return;
    const { inp, res, authority } = lastResult;
    const lines = [
      ["Field", "Value", "Notes"],
      ["Authority", authority ? authority.name : "", authority ? authority.ons_code : ""],
      ["Nation", authority ? authority.nation : "", ""],
      ["Proposed Dwellings", inp.dwellings, ""],
      ["Total GIA (m2)", inp.giaM2, ""],
      ["Site Area (ha)", inp.siteAreaHa, res.bngStatus],
      ["Adoptable Estate Road Works (GBP)", Math.round(res.adoptableRoadWorks), `${inp.roadLengthM}m length`],
      ["APC / S38 Bond Principal Security (GBP)", Math.round(res.bondPrincipal), "110% street works security"],
      ["S38 Vetting & Inspection Fee (GBP)", Math.round(res.s38VettingFee), ""],
      ["S38 Commuted Maintenance Sum (GBP)", Math.round(res.s38Commuted), ""],
      ["Surety Bond Annual Premium (GBP)", Math.round(res.suretyAnnualPremium), "2.5% p.a."],
      ["S278 Off-Site Works & Fees (GBP)", Math.round(res.s278Works + res.s278Fees), inp.s278Complexity],
      ["Section 106 Contributions (GBP)", Math.round(res.s106Total), ""],
      ["Community Infrastructure Levy (GBP)", Math.round(res.cilTotal), ""],
      ["Biodiversity Net Gain Cost (GBP)", Math.round(res.bngCost), res.bngStatus],
      ["Total Statutory Deductions (GBP)", Math.round(res.totalStatutory), `${res.statutoryPctGdv.toFixed(2)}% of GDV`],
      ["Gross Development Value (GBP)", Math.round(inp.gdvTotal), ""],
      ["Non-Residential SDLT (GBP)", Math.round(res.sdlt), "England/NI slab rates"],
      ["Maximum Sensible Land Bid RLV (GBP)", Math.round(res.maxLandBid), "Calculation only - not a RICS valuation"],
    ];
    const csv = lines
      .map((r) => r.map((v) => `"${String(v).replace(/"/g, '""')}"`).join(","))
      .join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `sectionscope-${authority ? authority.slug : "site"}-appraisal.csv`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  async function init() {
    if (!getEl("workbench-root")) return;
    try {
      const [authResp, comResp] = await Promise.all([
        fetch("assets/data/authorities.json"),
        fetch("assets/data/commerce.json"),
      ]);
      AUTHORITIES = await authResp.json();
      COMMERCE = await comResp.json();
    } catch (e) {
      console.error("Failed to load local datasets", e);
      return;
    }

    const sel = getEl("inp-authority");
    sel.innerHTML = AUTHORITIES.map(
      (a) => `<option value="${a.slug}">${a.name} (${a.nation})</option>`
    ).join("");

    const params = new URLSearchParams(window.location.search);
    const requestedSlug = params.get("authority");
    if (params.get("unlocked") === "1") {
      setUnlocked(true);
    } else {
      try {
        if (sessionStorage.getItem("sectionscope_dossier_unlocked") === "1") {
          setUnlocked(true);
        }
      } catch (_) {}
    }

    const initialAuth =
      AUTHORITIES.find((a) => a.slug === requestedSlug) ||
      AUTHORITIES.find((a) => a.mhclg_agreements_count > 500) ||
      AUTHORITIES[0];

    if (initialAuth) {
      sel.value = initialAuth.slug;
      applyAuthorityDefaults(initialAuth);
    }

    sel.addEventListener("change", () => {
      resolvedCountyName = "";
      resolvedPostcodeLabel = "";
      const found = AUTHORITIES.find((a) => a.slug === sel.value);
      applyAuthorityDefaults(found);
    });

    getEl("btn-postcode").addEventListener("click", lookupPostcode);
    getEl("inp-postcode").addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        lookupPostcode();
      }
    });

    [
      "inp-dwellings",
      "inp-gia",
      "inp-area-ha",
      "inp-priority-hab",
      "inp-road-len",
      "inp-cw-width",
      "inp-fw-width",
      "inp-s278",
      "inp-cil",
      "inp-s106",
      "inp-gdv",
      "inp-build-cost",
      "inp-profit-pct",
    ].forEach((id) => {
      const el = getEl(id);
      if (el) el.addEventListener("input", renderAll);
      if (el) el.addEventListener("change", renderAll);
    });

    document.querySelectorAll("[data-checkout-tier]").forEach((btn) => {
      btn.addEventListener("click", () =>
        openCheckoutModal(btn.getAttribute("data-checkout-tier"))
      );
    });

    const closeBtn = getEl("btn-close-modal");
    if (closeBtn) {
      closeBtn.addEventListener("click", () =>
        getEl("checkout-modal").classList.remove("open")
      );
    }

    const demoUnlockBtn = getEl("btn-confirm-unlock");
    if (demoUnlockBtn) {
      demoUnlockBtn.addEventListener("click", () => {
        if (!getEl("chk-b2b-confirm").checked) {
          getEl("modal-error").style.display = "block";
          return;
        }
        getEl("modal-error").style.display = "none";
        setUnlocked(true);
        getEl("checkout-modal").classList.remove("open");
      });
    }

    const csvBtn = getEl("btn-export-csv");
    if (csvBtn) csvBtn.addEventListener("click", exportCSV);

    const printBtn = getEl("btn-print-dossier");
    if (printBtn) {
      printBtn.addEventListener("click", () => {
        setUnlocked(true);
        window.print();
      });
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
