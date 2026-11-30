# N₂O emissions of a wastewater treatment plant: emission factors vs measurement

**Question:** How well do standard emission factors estimate the nitrous oxide (N₂O) emissions of a real wastewater treatment plant? Case study: Marselisborg wastewater treatment plant, Aarhus, Denmark, 2019.

**Main result:** For the same plant and year, the choice of emission factor changes the estimated N₂O emission by a factor of 5. The Danish standard method (DANVA 2012) underestimates the measured emission by 56%, and the IPCC 2019 default overestimates it by a factor of 2.2. The Danish 0.84% factor comes closest (16% above the measurement), but Marselisborg is one of the five plants it was derived from, so this is not an independent test (see Limitations).

![N2O method comparison](figures/n2o_method_comparison.png)

## Why it matters
N₂O from biological nitrogen removal is the largest single item in the carbon footprint of Danish wastewater utilities. Utilities, municipalities and companies with wastewater in their value chain usually estimate it with a fixed emission factor instead of measuring it. This project shows how much that choice matters.

## Data
| Data | Value | Source |
|---|---|---|
| Influent total N, 2019 | 530,728 kg N/yr | Miljøstyrelsen (2021), Table 1, p. 6 |
| Effluent total N, 2019 | 67,594 kg N/yr | Miljøstyrelsen (2021), Table 1, p. 6 |
| Measured whole-plant N₂O, Oct 2018 to Jan 2020 | 6.05 t N₂O/yr | Miljøstyrelsen (2021), Table 4, p. 23 |
| A. DANVA (2012) standard method | 4.99 kg N₂O per t influent N (scope 1); 0.0157 kg N₂O per kg effluent N (scope 3) | Miljøstyrelsen (2021), pp. 11 to 12 |
| B. Danish emission factor | 0.84% N₂O-N of influent total N; load-weighted mean of 5 bottom-aerated plants, range 0.24 to 1.24% | Miljøstyrelsen (2020) |
| C. IPCC 2019 Tier 1 default | 1.6% N₂O-N of influent total N | IPCC (2019) |

The reports are published by the Danish Environmental Protection Agency and may be cited with source. The PDFs are not included in this repository; download them from the links under Literature.

## Method
1. **Standard method (A):** scope 1 N₂O = influent N (t) × 4.99 kg N₂O/t N. N₂O formed from effluent nitrogen in the receiving water (Aarhus Bay) is reported separately as scope 3.
2. **Emission-factor methods (B, C):** N₂O-N = influent N × emission factor; N₂O = N₂O-N × 44/28.
3. **Comparison:** each estimate is expressed as t N₂O/yr, as % N₂O-N of influent N, and as a ratio to the measured emission.
4. **CO₂ equivalents:** t N₂O × GWP. The comparison itself uses t N₂O, so it does not depend on the GWP.

## Data-quality decisions
- All results are computed from unrounded input values.
- Scope 1 (formed in the plant) and scope 3 (formed in the receiving water) are kept separate.
- The report converts N₂O to CO₂e with a GWP of 296, the value from the IPCC Third Assessment Report (2001). This repository uses 296 only to reproduce the report, and also reports CO₂e with the current AR6 value (273).

## Validation
- The code reproduces the report's standard-method estimate: 783.91 t CO₂e/yr for scope 1 (report: 784) and 314.12 t CO₂e/yr for scope 3 (report: 314).
- The GWP behind the report's CO₂e values was identified from Table 4 (1,790 t CO₂e / 6.05 t N₂O = 296) and matches all three rows of the report.

## Results (scope 1, 2019)
| Method | % N₂O-N of influent N | t N₂O/yr | Ratio to measured | t CO₂e/yr (GWP 296) | t CO₂e/yr (AR6, GWP 273) |
|---|---|---|---|---|---|
| A. DANVA 2012 standard | 0.32 | 2.65 | 0.44 | 784 | 723 |
| B. Danish factor | 0.84 | 7.01 | 1.16 | 2,074 | 1,913 |
| C. IPCC 2019 Tier 1 | 1.60 | 13.34 | 2.21 | 3,950 | 3,643 |
| D. Measured | 0.73 | 6.05 | 1.00 | 1,791 | 1,652 |

## Limitations
- **Period mismatch:** N₂O was measured from 1 October 2018 to 1 January 2020 (15 months), while the nitrogen loads are for 2019, so the measured emission and the loads do not cover exactly the same period.
- **Partial measurement:** N₂O was measured in two of the four aeration tanks (tanks 1 and 3). The report's whole-plant value averages these two and multiplies by four, which assumes the unmeasured tanks behave the same.
- **Not independent for method B:** Marselisborg is one of the five plants whose load-weighted mean gives the 0.84% factor, so method B's closeness to the measurement is partly circular. Methods A and C are independent of the measurement.
- **N₂O only:** this is not a complete carbon footprint. Scope 2 (electricity and heat), methane from sludge digestion and handling, chemicals and sludge disposal are not included.
- **One plant, one period:** N₂O emissions vary strongly with load, temperature and season, so the result cannot show which emission factor is correct in general.

## How to run
Requires Python 3 with pandas and matplotlib.
```
python scripts/n2o_footprint.py
python scripts/plot_n2o_comparison.py
```
To use it for another plant, replace the values in `data/marselisborg_2019_inputs.csv` (keep the units in kg N/yr) and the measured value in `scripts/n2o_footprint.py`. The function `n2o_from_emission_factor()` accepts any emission factor in % N₂O-N.

## Literature
- IPCC (2019). *2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories*, Vol. 5, Ch. 6: Wastewater Treatment and Discharge.
- Miljøstyrelsen (2020). *Dataopsamling på måling og reduktion af lattergasemissioner fra renseanlæg*. MUDP, December 2020. ISBN 978-87-7038-254-0. https://www2.mst.dk/Udgiv/publikationer/2020/12/978-87-7038-254-0.pdf
- Miljøstyrelsen (2021). *Emissionsmonitering/beregning og minimeringstiltag for lattergas på Marselisborg Renseanlæg*. MUDP-rapport, March 2021. ISBN 978-87-7038-278-6. https://www2.mst.dk/Udgiv/publikationer/2021/03/978-87-7038-278-6.pdf
- Vangsgaard, A. K., Andersen, J. K. & Madsen, J. A. (2023). Vandrensning og klimagasser. *Vand & Jord*, 30(1), 43–45.
