# Results and Intervention Analysis

The analysis compares 103 model runs: 11 single interventions, 32 combinations of interventions and allocation rules, 12 equal-slot-budget strategies, and 48 sensitivity runs, plus facility-location searches. Results below use the default 249-tract study area unless stated otherwise and incorporate the November 30, 2026 correction to telehealth coverage.

## 1. Baseline: where are the access gaps?

| Measure | Baseline |
|---|---:|
| Annual care-seeking demand | 55,034 |
| Available annual intake slots | 32,078 |
| Assigned patients | 32,078 |
| Demand covered | 58.3% |
| Expected completed intakes | 27,047 |
| Expected attendance among assigned patients | 84.3% |
| Worst-off group coverage | 5.1% |

Coverage means the share of demand assigned to a slot, not the share completing treatment. Expected completed intakes account for modeled attendance probabilities. The worst-off group is the least-covered of eight insurance × vehicle-access groups.

**Capacity is the binding constraint:** all available slots are assigned, leaving roughly 42% of demand unmatched. Yet the maximum-flow reachability check finds that each group could be fully served if it had exclusive access to provider capacity. Under the default travel limits, low coverage among no-vehicle groups is therefore driven by competition for slots rather than insufficient reachable capacity.

## 2. Which individual interventions work best?

| Intervention | Expected completed intakes | Change from baseline |
|---|---:|---:|
| Capacity +10% | 29,653 | +2,606 |
| Capacity +20% | 32,219 | +5,172 |
| Capacity +50% | 39,480 | +12,433 |
| Telehealth 10% | 27,253 | +206 |
| Telehealth 20% | 27,439 | +392 |
| Telehealth 30% | 27,606 | +559 |
| Wait cap: 30 days | 27,431 | +384 |
| Wait cap: 14 days | 27,705 | +658 |
| Uninsured access everywhere | 27,060 | +13 |
| Max–min equity allocation | 26,475 | −572 |

Capacity expansion is the only tested standalone intervention that increases the total number of assignments under the default conditions. A 20% expansion raises overall coverage to 69.9%, although worst-off coverage is only about 12% under attendance-focused allocation.

Shorter waits and telehealth mainly improve attendance among the existing number of assigned patients. Expanding uninsured eligibility changes who can receive care, but without additional slots its effect on total completed intakes is small.

## 3. Equity and the price of fairness

The default optimizer prioritizes total expected attendance, which favors patients with shorter trips and higher modeled attendance. Max–min allocation instead prioritizes the least-served group.

Without adding capacity, max–min allocation raises minimum group coverage from **5.1% to 58.3%**, at the cost of 572 expected completed intakes (2.1%). This redistributes existing appointments: for example, Medicaid patients with a car go from 84.6% to 58.3% coverage.

Telehealth changes this trade-off substantially:

| Allocation rule | Expected completed intakes | Worst-off coverage |
|---|---:|---:|
| Baseline attendance-focused | 27,047 | 5.1% |
| Baseline max–min equity | 26,475 | 58.3% |
| 20% telehealth, attendance-focused | 27,439 | 3.3–43.8% |
| 20% telehealth, max–min equity | 27,359 | 58.3% |

With telehealth, the price of fairness falls from 572 to **80 expected intakes**, an approximately **86% reduction**. Combining telehealth and equity also produces 312 more expected completed intakes than the original baseline, with the same number of slots.

### Why telehealth alone does not guarantee equity

Virtual slots remove travel penalties, so eligible patients can have identical attendance weights for the same provider. Multiple assignments can therefore achieve exactly the same optimal totals while serving very different populations.

The November 30 correction found that the previously reported 19.1% worst-off coverage for 20% telehealth was just one optimal allocation. The full range is **3.3–43.8%**. Prioritizing video slots for no-vehicle groups can achieve 43.8% without reducing the attendance objective. Max–min allocation achieves 58.3% with a small attendance trade-off.

These are ranges across equally optimal assignments, not confidence intervals. An explicit allocation rule is needed to make equity outcomes meaningful.

## 4. Combining interventions

The study tested every combination of 20% capacity expansion, 20% telehealth, a 30-day wait cap and universal uninsured eligibility under both allocation rules.

Capacity and telehealth reinforce one another: together they add 5,757 expected completed intakes, about 194 more than the reported sum of their separate effects. Added slots can be offered virtually, removing travel barriers for more patients.

The strongest tested combination uses all four interventions:

- Attendance-focused allocation: **33,284 expected completed intakes**, up 6,237 (23%) from baseline.
- Max–min allocation: **33,198 expected completed intakes**, with 69.9% coverage for every group.

The equity cost in this combined scenario is only 86 expected intakes. The combination illustrates how expanding capacity and improving allocation can address volume and fairness together.

## 5. Where should additional capacity go?

The study compares strategies using the same number of additional annual slots, rather than the same financial expenditure. New clinics in this experiment accept all insurance categories and have 14-day waits.

| Strategy: 1,500 extra slots | Additional expected intakes | Worst-off coverage |
|---|---:|---:|
| Uniform expansion | +1,223 | 5.7% |
| Top five sites by shadow price | +1,300 | 5.7% |
| Greedy expansion with re-pricing | +1,293 | 6.7% |
| Three new clinics, attendance-focused placement | +1,356 | 11.2% |
| Three new clinics, equity-focused placement | +1,324 | 12.0% |

Shadow pricing identifies where one more slot produces the greatest marginal attendance gain. Targeting the five highest-value sites improves the gain per slot by about 6% over uniform expansion, but does not improve worst-off coverage in this comparison.

Facility location offers a different benefit: placing clinics near underserved populations can improve both attendance and equity. At 1,500 slots, choosing equity-focused placement over attendance-focused placement costs only 32 expected intakes and improves minimum coverage by 0.8 percentage points. At 3,000 slots, equity-focused placement achieves 12.4% minimum coverage versus 9.7% for attendance-focused placement.

West and North Philadelphia emerge as candidate areas. These location results reflect the assumed clinic capacity, waits and eligibility; they are not verified recommendations for particular properties. Equity-focused clinic placement is distinct from max–min patient allocation.

## 6. Sensitivity analysis: which conclusions hold up?

Eight policies were evaluated under six configurations: default assumptions, alternative piecewise wait effects, stronger travel decay, evening transit, stricter travel limits and unfavorable telehealth attendance.

The clearest example of sensitivity is the comparison between telehealth and shorter waits:

| Assumption | 20% telehealth gain | 30-day wait cap gain |
|---|---:|---:|
| Default | +392 | +384 |
| Stronger wait effect | +316 | +580 |
| Stronger travel effect | +754 | +365 |
| Unfavorable telehealth effect | +159 | +384 |

Gains are relative to the corresponding baseline under each assumption.

**Robust findings:** capacity expansion remains the strongest standalone intervention by completed intakes; all four interventions together remain the strongest tested combination. Evening transit and the tested stricter travel limits have little effect on total outcomes.

**Sensitive findings:** the ranking of telehealth versus shorter waits changes. The price of equity also rises from 572 to 1,028 expected intakes under stronger travel decay. The combined telehealth–equity policy was evaluated only under default assumptions, so its 86% reduction in fairness cost has not yet been established across the other configurations.

The choice of attendance formula affects absolute results: the alternative Zhang-based wait model lowers baseline expected completions from 27,047 to 22,029 without changing the number assigned. This is why policy comparisons should be evaluated under multiple assumptions.

## 7. Implications for resource allocation

The results suggest four priorities for further policy evaluation:

1. Expand outpatient intake capacity to address the overall supply shortfall.
2. Pair telehealth with explicit equity targets or transportation-barrier prioritization rather than assuming virtual care will automatically reach underserved groups.
3. Use shadow prices and facility-location analysis to compare targeted expansion with new clinics; consider actual staffing, property and operating costs before investment.
4. Reduce waiting times and expand affordable uninsured access alongside capacity, using local provider and attendance data to refine the model.

The central finding is that **healthcare access depends on both the amount of available capacity and how that capacity is distributed**. Efficiency and equity need not be opposing goals when interventions reduce the barriers that make equitable allocation costly.

## Reproducing the analysis

Run from the project root:

```bash
python analysis/intervention_experiments.py
python analysis/make_figures.py
```

The documented experiment runtime is approximately 15 minutes. Results are written to `analysis/outputs/intervention_results.csv`; figures are in `docs/figures/`. The interactive simulator supports exploring the underlying scenarios through its intervention and Network controls. See [Methodology](METHODOLOGY.md) for formulas and research sources.
