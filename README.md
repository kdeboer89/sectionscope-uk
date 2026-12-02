# SectionScope UK (`sectionscope.co.uk`)

Automated UK B2B pre-acquisition statutory infrastructure, **Advance Payments Code (APC `s.219–225`)** street-security bond, **Section 38 / Section 278** highways, **Section 106 / s.75 / s.76** planning obligations, **CIL**, **2026 Biodiversity Net Gain (`SI 2026/790`)**, and **Q3 2026 Residual Land Value** screening platform across all **394 UK Local Planning & Roads Authorities**.

- **Live Web Application:** https://kdeboer89.github.io/sectionscope-uk/
- **Programmatic SEO Directory (394 UK Authorities):** https://kdeboer89.github.io/sectionscope-uk/councils/
- **Data Licence:** 100% Open Government Licence v3.0 (`files.planning.data.gov.uk`, `legislation.gov.uk`, ONS Open Geography, `postcodes.io`). Zero personal data processed (UK GDPR & PECR cookie-free architecture).

## Autonomous Operations

1. **Weekly Self-Updating Data & SEO Pipeline:** `.github/workflows/refresh-and-deploy.yml` runs automatically every Monday at `05:30 UTC` on GitHub Actions, harvesting the latest GOV.UK MHCLG CSV datasets, running the `pytest` compliance & math suite, compiling 399 static pages + `sitemap.xml`, and deploying to GitHub Pages at **£0.00/month** infrastructure cost.
2. **Activating Paid Stripe Checkout (2-Minute Owner KYC Binding):**
   Edit `config/commerce.json` and populate:
   - `"stripe_single_pack_url"` (`£39` Single-Site Dossier Stripe Payment Link, redirect return URL `?unlocked=1`)
   - `"stripe_pro_monthly_url"` (`£99/mo` Practice Unlimited Stripe Payment Link, redirect return URL `?unlocked=1`)

## Local Build & Test

```bash
python3 -m src.harvest_ogl
python3 scripts/build_site.py
pytest -q
```
