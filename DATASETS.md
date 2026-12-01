# Data Sources and Dataset Construction

The simulator combines three datasets: Census tract demographics (A), estimated patient demand (B), and outpatient mental healthcare providers (C). Census geography and transportation data connect demand to supply. Published statistics provide calibration targets; scenario assumptions fill in attributes for which local observations were unavailable.

## Dataset A — Philadelphia population and demographics

**Output:** `philadelphia_tracts_DEMO_CALIBRATED.csv` (408 tracts, 391 populated; 1,579,706 residents).

Tract IDs, population and supplied race/ethnicity counts were preserved from `2024_census_tract.json` and `tract_demographics.json`. Adult age groups (18–34, 35–64 and 65+) were generated using the 2024 Philadelphia County age distribution in `Vital_Population_Cty.csv`. Ages 18–19 were approximated as two-fifths of the 15–19 age band. Tract age shares were varied and adjusted to match county proportions, producing approximately 1.24 million adults.

### Demographic benchmarks

| Attribute | Calibration target | Source |
|---|---:|---|
| Poverty | 21.4% | [Data USA, Philadelphia (2024)](https://datausa.io/profile/geo/philadelphia-pa) |
| Medicaid | 28.3% | Data USA (2024) |
| Medicare | 9.64% | Data USA (2024) |
| Uninsured | 7.11% | Data USA (2024) |
| Median household income | $61,953 | Data USA (2024) |
| Households without a vehicle | 27.91% | [ACS B08201, 2020–2024](https://voteofusa.com/data/rankings/no-vehicle/) |
| Public transit commute share | Approximately 20% | [Census Reporter](https://censusreporter.org/profiles/06000US4210160000-philadelphia-city-philadelphia-county-pa/) |
| Frequent mental distress | 19% scenario anchor | [Philadelphia mental health profile (2022)](https://www.hivphilly.org/media/documents/Epidemiological_Profile_Mental_Health.pdf), describing nearly one in five adults |

A reproducible random tract factor (seed `20261110`, independent of race/ethnicity) generated local variation. Rates were adjusted so their population-weighted averages matched the benchmarks. Medicare also depended on the modeled senior share. Income was anchored to the city median using an exponential relationship with the tract factor; distress was calibrated using adult population weights.

This calibration approximates household and worker statistics using population weights because the corresponding tract denominators were unavailable. The 19% distress anchor is not a measured tract-level CDC PLACES rate, and the income anchor does not reconstruct the actual citywide household median.

**Generation script:** `build_calibrated_demo.py`.

## Dataset B — Estimated mental healthcare demand

**Output:** `synthetic_cohorts.csv` (9,384 cohorts across 391 populated tracts).

Each tract was divided into 24 groups: three adult age bands × four insurance categories × two vehicle-access categories. Each group represents an expected population rather than individual patient records.

Insurance probabilities were adjusted by age and normalized to sum to one. Private/other insurance was the residual category. Vehicle access was estimated using the tract household no-vehicle rate, adjusted by insurance group and approximately recentered to that rate. Dual Medicare/Medicaid eligibility was simplified into exclusive categories; no individual-level joint survey data were used.

### Cohort assumptions

| Age | Medicaid | Medicare | Private/other | Uninsured | Relative mental health need |
|---|---:|---:|---:|---:|---:|
| 18–34 | 1.35 | 0.18 | 1.05 | 1.45 | 1.12 |
| 35–64 | 1.00 | 0.55 | 1.12 | 1.05 | 1.00 |
| 65+ | 0.55 | 6.50 | 0.38 | 0.25 | 0.72 |

These multipliers are scenario choices, not fitted coefficients. No-vehicle multipliers by insurance (in the same order) were 1.22, 1.05, 0.80 and 1.15. Relative mental health need also used the tract distress rate divided by 19% (bounded to 0.55–1.60) and a 1.06 multiplier for no-vehicle cohorts.

### Estimating annual demand

The main prevalence benchmark is **24.77% past-year any mental illness (AMI)** among adults in Philadelphia Region 36, from [SAMHSA's 2021–2023 NSDUH substate estimates](https://www.samhsa.gov/data/data-we-collect/nsduh-national-survey-drug-use-and-health/substate-releases/2021-2023), Table 32. Serious mental illness (6.80%, Table 33) was used for context only, not added to AMI.

Relative need scores were scaled and bounded to 3–65% so that the adult-weighted mean matched 24.77%. The model then assumes that **30% of adults with modeled need seek care annually**, with **six visits per care seeker**. Both are scenario assumptions rather than survey-derived utilization rates.

```text
Cohort population = tract age population × insurance probability × vehicle-access probability
Annual care seekers = cohort population × calibrated need rate × 0.30
Annual visits = annual care seekers × 6
```

Across all populated tracts, this produces approximately **92,372 annual care seekers** and **554,230 annual visits**. The simulator uses care seekers, not repeat visits, because provider capacity represents new-patient intakes. In the default 249-tract study area, age groups are aggregated into 1,992 tract × insurance × vehicle-access nodes, representing 55,034 annual care-seeking episodes.

**Generation script:** `build_dataset_b.py`; checks: `dataset_b_validation.json`.

## Dataset C — Outpatient mental healthcare providers

**Output:** `providers_geocoded_v2.csv` (77 provider records).

Three directory extracts were screened for routine adult outpatient therapy/counseling and psychiatry:

- `dbhids_city_funded_providers.csv` — 134 publicly funded program records ([DBHIDS](https://dbhids.org/)).
- `philadelphia_outpatient_mental_health_providers.csv` — 68 outpatient directory records.
- `philly_medicare_eligible_behavioral_neuro_clinicians.csv` — 1,667 clinician records used for cross-checking, not treated as separate clinics.

Two screening passes retained 68 outpatient and nine DBHIDS records. Crisis-only, inpatient, residential, substance-use-only, youth-only and unrelated services were intended to be excluded. [Community Behavioral Health](https://cbhphilly.org/members/provider-directory/) and the [Pennsylvania Human Services Provider Directory](https://www.humanservices.dhs.pa.gov/human_service_provider_directory/) informed the screening approach. Co-located records, one out-of-city address and a potentially youth-oriented program remain items for verification.

### Provider attributes

Providers were classified heuristically by name and source. Insurance flags were sampled independently from the following probabilities, using seed `20261110`:

| Provider category | Medicaid | Medicare | Private | Affordable uninsured access |
|---|---:|---:|---:|---:|
| Community/public | 94% | 65% | 77% | 70% |
| Hospital-affiliated | 85% | 83% | 92% | 40% |
| Private/small practice | 48% | 50% | 91% | 25% |
| Unknown | 76% | 64% | 83% | 48% |

Capacity and waiting times were generated using these category-specific assumptions:

| Provider category | Clinicians | New intakes per clinician/week | Starting median wait |
|---|---:|---:|---:|
| Community/public | 4–14 | 0.8–2.0 | 35 days |
| Hospital-affiliated | 6–20 | 0.7–1.7 | 49 days |
| Private/small practice | 1–4 | 0.5–1.8 | 48 days |
| Unknown | 2–9 | 0.6–1.9 | 42 days |

Annual capacity is the rounded product of clinician count, weekly new-patient intake rate and 46 working weeks. Waits were sampled from a lognormal distribution (log-scale standard deviation 0.46), allowing a long right tail. Starting medians were multiplied by 1.12 for intake rates below one per week or 0.94 for rates above 1.6, and final waits were bounded to 3–180 days.

The resulting network has **32,078 annual new-patient slots**, a **43-day median wait**, and 62 Medicaid-, 52 Medicare-, 69 private-insurance- and 35 uninsured-access records. The numeric provider priors were scenario choices, not fitted to published studies; the literature informed the broader modeling context. Waits remain fixed unless explicitly changed by an intervention.

**Generation script:** `build_provider_scenario.py`; audit: `providers_scenario_assumptions_audit.csv`. Addresses were cleaned and geocoded separately; all 77 records have coordinates, although the geocoding service and point accuracy were not independently documented.

## Geography and transportation

The original demand datasets contained demonstration grid coordinates. The current simulator replaces those with real 2024 Census Gazetteer tract internal points and cartographic boundaries. It uses a 5.36-mile study-area circle containing the provider records, covering 249 populated tracts.

Driving times use [OpenStreetMap](https://www.openstreetmap.org/) roads; transit times use SEPTA GTFS schedules, including walking, waiting and transfers. R5 computes network travel times, with median Tuesday, November 17, 2026 departures from 7–9 AM as the default. Midday and evening alternatives are also available. Driving assumes free-flow conditions.

The geographic preparation scripts are `prepare_census_tract_points.py`, `prepare_tract_boundaries.py` and `prepare_travel_times.py`. Their outputs include `data/tract_representative_points.csv`, `assets/tract_boundaries.js`, `data/travel_times.csv` and `data/travel_times_meta.json`.

For how these inputs become a graph, how attendance research is incorporated, and how assignments are optimized, see [Methodology](METHODOLOGY.md). For the resulting intervention comparisons, see [Results](RESULTS.md).
