# BubbleLens AI — Data Verification Checklist

All numeric company values, risk indicators, historical series, and ecosystem relationships in this demo build are marked `illustrative` (`sourceUrl: ""`) so no unverified numbers are presented as verified company filings.

Use this checklist to verify records against official filings and upgrade `dataStatus` from `"illustrative"` to `"verified"` (with an authoritative `sourceUrl` and `asOf` date).

## 1. Company Financial Records (`src/data/companies.json`)

| Company | Fields to Verify | Suggested Filing / Source | Notes |
| --- | --- | --- | --- |
| **NVIDIA (NVDA)** | `revenueB`, `revenueGrowthPct`, `capexB`, `capexGrowthPct`, `operatingCashFlowB`, `debtB`, `aiInfraExposure` | Form 10-K / Form 10-Q (SEC EDGAR), Q3/FY Earnings Release | Verify Data Center revenue share for `aiInfraExposure` and consolidated cash flow statement. |
| **Microsoft (MSFT)** | `revenueB`, `revenueGrowthPct`, `capexB`, `capexGrowthPct`, `operatingCashFlowB`, `debtB`, `aiInfraExposure` | Form 10-K / Form 10-Q (SEC EDGAR), Quarterly Earnings Call | Verify additions to property & equipment plus finance leases (`capexB`) and Azure AI contribution commentary. |
| **Alphabet (GOOGL)** | `revenueB`, `revenueGrowthPct`, `capexB`, `capexGrowthPct`, `operatingCashFlowB`, `debtB`, `aiInfraExposure` | Form 10-K / Form 10-Q (SEC EDGAR), Earnings Release | Verify purchases of property and equipment and Google Cloud operating metrics. |
| **Amazon (AMZN)** | `revenueB`, `revenueGrowthPct`, `capexB`, `capexGrowthPct`, `operatingCashFlowB`, `debtB`, `aiInfraExposure` | Form 10-K / Form 10-Q (SEC EDGAR), Earnings Release | Verify purchases of property and equipment (including AWS infrastructure) and AWS segment growth. |
| **Meta Platforms (META)** | `revenueB`, `revenueGrowthPct`, `capexB`, `capexGrowthPct`, `operatingCashFlowB`, `debtB`, `aiInfraExposure` | Form 10-K / Form 10-Q (SEC EDGAR), Earnings Release | Verify capital expenditures guidance and Reality Labs vs. AI infrastructure disclosures. |
| **Oracle (ORCL)** | `revenueB`, `revenueGrowthPct`, `capexB`, `capexGrowthPct`, `operatingCashFlowB`, `debtB`, `financingDependence` | Form 10-K / Form 10-Q (SEC EDGAR), Earnings Release | Verify OCI revenue growth, capital expenditure surge, and long-term debt schedule. |
| **OpenAI (Private)** | `revenueB`, `revenueGrowthPct`, `capexB`, `capexGrowthPct`, `operatingCashFlowB`, `debtB`, `financingDependence` | Official company announcements, audited investor disclosures (if public), SEC filings of strategic partners | Private company: many metrics remain `"unavailable"` or `"illustrative"` unless formally disclosed. |
| **CoreWeave (CRWV / Private-to-Public Filings)** | `revenueB`, `revenueGrowthPct`, `capexB`, `capexGrowthPct`, `operatingCashFlowB`, `debtB`, `financingDependence` | Form S-1 / Form 10-K / Form 10-Q (SEC EDGAR), Debt Facility Announcements | Verify GPU-backed credit facilities, customer concentration, and capital lease obligations. |

## 2. Ecosystem Relationships (`src/data/relationships.json`)

| Edge / Relationship | Fields to Verify | Suggested Filing / Source | Notes |
| --- | --- | --- | --- |
| Hyperscaler & AI Lab Cloud Commitments | `type`, `label`, `magnitudeNote` | Form 10-K (Commitments & Contingencies / Remaining Performance Obligations), 8-K | Verify multi-year cloud compute commitments and RPO concentration. |
| Hardware Supply & Allocation Links | `type`, `label`, `magnitudeNote` | Form 10-K (Customer Concentration / Risk Factors), Earnings Releases | Confirm whether >10% customer concentration is explicitly disclosed. |
| Debt & GPU-Backed Credit Facilities | `type`, `label`, `magnitudeNote` | Form 10-K / S-1 Debt Footnotes, Form 8-K Credit Agreements | Verify principal amounts, collateral terms, and covenant structures. |
| Strategic Equity Investments | `type`, `label`, `magnitudeNote` | Form 10-K (Investments / Related-Party Footnotes), 8-K | Verify carrying value, non-cash cloud credit structures, and commitment conditions. |

## 3. Macro Indicators, Sources & Historical Series

| Dataset | Fields to Verify | Suggested Filing / Source |
| --- | --- | --- |
| `src/data/riskIndicators.json` | `numericValue`, `valueDisplay`, `asOf` | Aggregated SEC 10-K/10-Q filings, BEA/Fed credit data, hyperscaler guidance |
| `src/data/historicalRisk.json` | `overall` and dimension series | Backfilled quarterly 10-Q panels using consistent Risk Engine weights |
| `src/data/researchSources.json` | `url`, `summaryPassages`, `date` | Primary SEC filings, Federal Reserve Financial Stability Reports, BIS / IMF / peer-reviewed papers |
| `src/data/news.json` | `url`, `keyClaims`, `evidence` | Original press releases, SEC 8-K filings, reputable financial press archives |
