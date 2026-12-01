# Methodology

The simulator connects people seeking outpatient mental healthcare to providers with limited annual intake capacity. It first builds a feasible network, estimates attendance for each connection, and then uses mathematical optimization to allocate appointments. Alternative policies are evaluated by changing the network or its allocation rules.

## 1. Building the datasets

### Patient demand

The starting dataset contains 408 Census tracts (391 populated), with supplied Census population and race/ethnicity counts. Adult age composition is modeled using 2024 county age shares; insurance, poverty and vehicle-access rates are calibrated to published Philadelphia benchmarks. Seeded variation creates differences between tracts. Examples of calibration targets are Medicaid 28.3%, Medicare 9.64%, uninsured 7.11%, and households without vehicles 27.91%.

Each populated tract is divided into 24 cohorts: three adult age bands (18–34, 35–64, 65+), four mutually exclusive insurance categories (Medicaid, Medicare, private/other, uninsured), and two household vehicle-access categories. Age-specific insurance and insurance-specific vehicle multipliers are scenario choices; household vehicle access is a proxy for individual access.

For a cohort, its expected population is

$$N = N_{r,a} P(k\mid r,a) P(v\mid r,k)$$

where $r$ is tract, $a$ age, $k$ insurance and $v$ vehicle access. Relative mental-health need is calculated from age multipliers (1.12, 1.00, 0.72), tract distress relative to a 19% scenario anchor (ratio bounded to 0.55–1.60), and a vehicle multiplier (1.00 or 1.06). Need rates are scaled and bounded to 3–65% so their adult-population-weighted mean matches the regional 24.77% prevalence of any mental illness from SAMHSA's 2021–2023 NSDUH.

Annual care-seeking demand is

$$D=N\times P(\text{mental-health need})\times 0.30.$$

The 30% care-seeking rate is a project assumption. The original dataset also assumes six visits per seeker, but the live model uses **annual new-patient intakes**, not recurring visits. The full dataset has 9,384 cohorts and about 92,372 annual care seekers. In the default study area, age groups are aggregated into 1,992 tract × insurance × vehicle nodes, representing 55,034 annual care-seeking episodes.

Sources: [SAMHSA NSDUH substate estimates](https://www.samhsa.gov/data/data-we-collect/nsduh-national-survey-drug-use-and-health/substate-releases/2021-2023), [Data USA Philadelphia](https://datausa.io/profile/geo/philadelphia-pa), supplied Census extracts and county age counts. See the cohort inputs in `data/` and the original generation scripts `build_calibrated_demo.py` and `build_dataset_b.py` (if retained).

### Provider supply

Two screening passes across 1,869 source records from DBHIDS, outpatient and Medicare clinician directories retained 77 directory-supported records. These are modeled provider nodes, not necessarily 77 distinct verified clinics. Addresses were cleaned and geocoded. Providers were assigned heuristic categories (community/public, hospital-affiliated, private/small practice or unknown).

Insurance flags are independently sampled using category-specific assumptions. Uninsured acceptance represents an affordable pathway to care. Annual capacity is generated as

$$C_j=\operatorname{round}(\text{clinicians}_j\times\text{weekly new intakes per clinician}_j\times46).$$

Staffing, intake rates and 46 working weeks are scenario assumptions. Waits are sampled from a lognormal distribution (log-scale standard deviation 0.46), with category medians of 35, 49, 48 and 42 days respectively, adjusted for intake rate and bounded to 3–180 days. The generation seed is `20261110`. The resulting baseline has 32,078 annual slots and a median wait of 43 days.

**In the project:** `data/`, provider pins and provider editor. The original supply generation script is `build_provider_scenario.py` (if retained).

## 2. Geography and travel

The live model replaces the original demonstration grid with 2024 Census tract internal points and cartographic boundaries. The default study area is the smallest circle containing the provider records (5.36-mile radius; 249 tracts).

R5 computes shortest-path travel times using OpenStreetMap roads for driving and SEPTA schedules for transit, including walking, waiting and transfers. Driving is free-flow; transit uses median times over departures on November 17, 2026, with 7–9 AM as the default and midday/evening alternatives. Added clinics use the nearest tract's travel times.

**In the project:** `prepare_travel_times.py`, `prepare_census_tract_points.py`, `prepare_tract_boundaries.py`, `data/travel_times.csv`, `data/travel_times_meta.json`; map and **Travel & reachability** controls. The study radius is configurable in `engine.py`.

## 3. Constructing the graph

The access network is a bipartite graph $G=(U\cup V,E)$: patient groups $U$ on one side, providers $V$ on the other. Each patient group $i$ has annual demand $D_i$; each provider $j$ has capacity $C_j$. An edge $(i,j)$ exists only when insurance is accepted and travel is within the selected limit (45 minutes driving or 60 minutes transit by default).

An edge carries an attendance probability $p_{ij}$ and an assignment amount $x_{ij}$. For speed, the solver retains the 12 nearest and five shortest-wait compatible providers per group. Optimization is exact on this reduced graph.

**In the project:** `engine.py`; map connections show optimized assignments, not routes. Insurance changes add or remove edges; capacity changes node limits; new clinics add nodes.

## 4. Estimating attendance

### Waiting time

The default model uses Wang et al. (2023), who reported 5% lower attendance odds per additional week of waiting. Writing $O_7$ for reference odds at seven days, the relationship is

$$O(d)=O_7(0.95)^{(d-7)/7},\qquad p_{wait}(d)=\frac{O(d)}{1+O(d)}.$$

Odds are $p/(1-p)$, so a 5% reduction in odds is not a five-percentage-point reduction in probability. The documented reference curve is approximately 91% at seven days and 85% at 90 days; the exact reference constant should be checked in `engine.py`.

The alternative piecewise model uses Zhang et al. (2020), whose reported no-show rates at one week, one month and three months were 9%, 28.6% and 36%. The corresponding attendance anchors are 91%, 71.4% and 64%. This gives a stronger wait penalty. The source documentation does not specify the exact interpolation/extrapolation implementation.

Sources: [Wang et al. (2023)](https://pubmed.ncbi.nlm.nih.gov/37141046/), [Zhang et al. (2020)](https://pubmed.ncbi.nlm.nih.gov/32692133/).

### Travel time

Travel reduces attendance through an exponential multiplier:

$$f(t)=e^{-\ln(2)t/H},$$

where $t$ is travel minutes and $H$ is the half-life. The assumed default $H=60$ means a 60-minute trip halves the wait-based attendance probability. A stronger $H=30$ option is informed by a Finnish study reporting 36% fewer visits beyond 30 minutes compared with within 15 minutes. That study measured utilization, not first-intake attendance, so 30 minutes is a sensitivity choice rather than a fitted local effect.

The group's alternative travel score is $T(t)=100-t$ through 30 minutes, then $\max(0,70-3(t-30))$. Its multiplier is $T(t)/100$.

The final in-person edge weight combines both barriers:

$$p_{ij}=p_{wait}(d_j)f(t_{ij}).$$

Insurance is a hard eligibility filter rather than an attendance penalty. This avoids automatically deprioritizing Medicaid or uninsured patients based on assumed no-show behavior.

Sources: [Finnish utilization study](https://pubmed.ncbi.nlm.nih.gov/36451184/), [insurance and scheduling evidence](https://pubmed.ncbi.nlm.nih.gov/28274334/). Chaiyachati et al. (2018) found no attendance improvement from free rides in a Philadelphia primary-care trial, motivating caution about travel effects.

**In the project:** `engine.py`, wait model and travel-effect selectors, **Likely to attend** ranking in Patient view.

## 5. Allocating appointments with linear programming

The decision variable $x_{ij}$ is the number of annual care-seeking episodes assigned from group $i$ to provider $j$. The constraints are

$$\sum_j x_{ij}\le D_i,\qquad \sum_i x_{ij}\le C_j,\qquad x_{ij}\ge0.$$

Assignments cannot exceed patient demand or provider capacity, and are zero outside feasible edges. The default optimization is lexicographic: solve one objective, then preserve its optimum while solving the next.

**Stage 1 — maximum flow:** maximize $F=\sum_{ij}x_{ij}$ to assign as many patients as possible.

**Stage 2 — expected attendance:** maximize $Z=\sum_{ij}p_{ij}x_{ij}$ while requiring $\sum_{ij}x_{ij}=F^*$, the Stage 1 optimum. For example, 100 assignments with attendance probability 0.8 contribute 80 expected completed intakes.

### Max–min equity

For each of eight insurance × vehicle groups $g$, let $D_g$ be its total demand and $X_g$ its assignments. Coverage is $X_g/D_g$. The equity rule maximizes the lowest coverage:

$$\max z\quad\text{subject to}\quad X_g\ge zD_g\quad\text{for every }g.$$

The model then maximizes expected attendance at the optimal fairness level. This prevents a high overall attendance objective from ignoring groups with lower modeled attendance. The price of fairness is the difference between attendance-optimal and equity-optimal expected completions under the same intervention.

**In the project:** `engine.py` uses SciPy `linprog` with HiGHS; select the equity scenario and inspect the eight coverage groups in the results panel.

## 6. Additional graph methods

**Shadow pricing.** A shadow price estimates the benefit of one additional annual slot at a provider. The Stage 1 dual gives the change in maximum flow $\Delta F_j$; Stage 2 duals give the marginal attendance gain $-(\lambda_j+\Delta F_j\mu)$, using the solver's minimization sign convention. Here $\lambda_j$ is the capacity dual and $\mu$ the fixed-total dual. Values were checked by adding 1 and 100 slots and re-solving. Equity-specific shadow prices are not displayed because degenerate duals were uninformative.

**Facility location.** The search considers 249 tract internal points. For a candidate clinic $q$, the screening score for assigning a slot to group $i$ is $p_{iq}-u_i$, where $u_i$ is the demand dual in the screening convention. Slots are filled greedily to estimate site gains. The top ten candidates for attendance are evaluated with exact LP re-solves. The worst-off coverage search also uses spatially spread candidates and neighborhood refinement (28 exact solves). Multiple clinics are placed sequentially. This heuristic draws on maximal-covering and p-median location ideas; exhaustive validation for one 500-slot clinic found the true best site for both goals.

**Reach versus competition.** Solve a maximum-flow problem for each insurance × vehicle group alone, with full provider capacities and all feasible edges. If $F_g^{alone}$ is that flow, potential reach is $R_g=F_g^{alone}/D_g$. Joint coverage is $J_g=X_g/D_g$. The unserved fraction decomposes as

$$1-J_g=(1-R_g)+(R_g-J_g).$$

The first term is insufficient reachable capacity; the second is the gap associated with competition and joint allocation. This distinguishes geographical/eligibility limitations from allocation effects.

**In the project:** Network tab → **Where would more capacity help?**, **Best location for a new clinic**, and group reach checks. The mathematical foundations are maximum flow (Ford–Fulkerson), LP duality and facility location (Church–ReVelle; Hakimi).

## 7. Modeling interventions and patient choice

- **Capacity:** change $C_j$ uniformly or at selected sites.
- **Insurance:** add eligibility edges, including affordable uninsured access.
- **Shorter waits:** cap $d_j$ or edit individual providers. Lesaca (2017) and Pace et al. (2018) motivate shorter scheduling windows; their effect sizes are not added separately to the wait model.
- **Telehealth:** move 0–50% of each provider's slots to virtual nodes. Insurance and waits stay the same, but travel restrictions and penalties disappear. Attendance odds are multiplied by 1 (neutral), 1.56 (favorable, Pullyblank et al. 2024) or 0.73 (unfavorable, Bhatta et al. 2023). These contrasting studies motivate sensitivity scenarios. Total capacity stays unchanged.

Patient view also implements the group's separate accessibility ranking index:

$$A=I\,C\,[wT(t)+(1-w)W(d)].$$

Here $I$ filters insurance eligibility, $C=1$ because individual availability is unknown, and $w$ is 0.6, 0.5 or 0.4. The wait score $W(d)$ is $100-d$ through day 7, $93-2(d-7)$ through day 30, and $47-0.5(d-30)$ thereafter, floored at zero. The interface compares rankings across weights. This score is **not a probability or the optimizer's objective**.

**In the project:** intervention controls, provider editor, Patient view → **Group accessibility score**; `POST /api/patient`. The scheduling evidence includes [Lesaca (2017)](https://pxjournal.org/journal/vol4/iss1/14).

## 8. Sensitivity analysis and validation

Sensitivity analysis changes assumptions rather than policies, then re-solves the same interventions. The analysis compares the default with alternative wait effects, a 30-minute travel half-life, evening transit, stricter travel limits (30/45 minutes), and unfavorable telehealth attendance. Earlier research also tested random provider removals. This identifies which policy rankings depend on the chosen assumptions.

Because multiple allocations can achieve identical optimal totals, additional LPs fix both total assignments and expected completions and bound group coverage across tied solutions. This is particularly important for telehealth, whose travel-free edges can have identical weights. These ranges describe allocation ambiguity, not statistical confidence intervals.

Validation includes flow conservation, marginal-price re-solves, exhaustive location search for one configuration and comparisons with published attendance, wait and insurance evidence. The model uses static waits, annual demand, simplified insurance categories and no explicit digital-access or clinical-suitability constraints. The documented test status is two of seven checks failing on outdated geography assumptions; this consolidation does not rerun tests.

**In the project:** `analysis/intervention_experiments.py`, `analysis/outputs/intervention_results.csv`, `analysis/make_figures.py`, `tests/`, and `research/`. See [Results](RESULTS.md) for the conclusions.
