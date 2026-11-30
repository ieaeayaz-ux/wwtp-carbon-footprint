"""N2O emissions of a wastewater treatment plant: the standard Danish
method, emission-factor methods, and a comparison with measurements."""

import pandas as pd

N_TO_N2O = 44 / 28  # mass of N2O per mass of N2O-N

# Standard Danish method, DANVA (2012), cited in MUDP (2021), pp. 11-12
EF_INFLUENT_KG_N2O_PER_T_N = 4.99     # Scope 1: N2O formed in the plant
EF_EFFLUENT_KG_N2O_PER_KG_N = 0.0157  # Scope 3: N2O formed in the receiving water

# Emission factors in % N2O-N of influent total N
EF_DANISH_PCT = 0.84  # Miljostyrelsen (2020): load-weighted mean of 5 bottom-aerated plants, incl. Marselisborg
EF_IPCC_PCT = 1.6     # IPCC 2019 Refinement, Vol. 5, Ch. 6, Tier 1 default

# Measured whole-plant N2O, Marselisborg, Oct 2018 - Jan 2020, MUDP (2021) Table 4
MEASURED_T_N2O = 6.05


def read_n_loads(inputs_csv):
    """Return influent and effluent total N in kg N/year, after a unit check."""
    data = pd.read_csv(inputs_csv).set_index("parameter")
    for name in ["total_n_influent", "total_n_effluent"]:
        if data.loc[name, "unit"] != "kg N/yr":
            raise ValueError(f"{name} must be in kg N/yr, found {data.loc[name, 'unit']}")
    n_in_kg = data.loc["total_n_influent", "value"]
    n_out_kg = data.loc["total_n_effluent", "value"]
    return n_in_kg, n_out_kg


def n2o_standard_method(inputs_csv, gwp_n2o):
    # 1-2. Read the CSV and look up influent and effluent N in kg N/year
    n_in_kg, n_out_kg = read_n_loads(inputs_csv)

    # 3-4. Scope 1: influent N in tonnes times kg N2O per tonne N, then kg to tonnes
    scope1_t_n2o = (n_in_kg / 1000) * EF_INFLUENT_KG_N2O_PER_T_N / 1000

    # 5. Scope 3: effluent N in kg times kg N2O per kg N, then kg to tonnes
    scope3_t_n2o = n_out_kg * EF_EFFLUENT_KG_N2O_PER_KG_N / 1000

    # 6-7. Convert to CO2e and return
    return {
        "scope1_t_n2o": scope1_t_n2o,
        "scope1_t_co2e": scope1_t_n2o * gwp_n2o,
        "scope3_t_n2o": scope3_t_n2o,
        "scope3_t_co2e": scope3_t_n2o * gwp_n2o,
    }


def n2o_from_emission_factor(inputs_csv, ef_percent_n2o_n, gwp_n2o):
    # 1-2. Read the CSV, look up influent N and convert kg to tonnes -> t N/year
    n_in_kg, _ = read_n_loads(inputs_csv)
    n_in_t = n_in_kg / 1000

    # 3. Emission factor from % to fraction -> no unit
    ef_fraction = ef_percent_n2o_n / 100

    # 4. N2O-N emitted -> t N2O-N/year
    n2o_n_t = n_in_t * ef_fraction

    # 5. N2O-N to N2O mass; already in tonnes -> t N2O/year
    n2o_t = n2o_n_t * N_TO_N2O

    # 6. Convert to CO2e -> t CO2e/year
    return n2o_t, n2o_t * gwp_n2o


def compare_methods(inputs_csv, gwp_n2o):
    # 7. Run methods A, B, C and the measurement, and collect them in one table
    n_in_t = read_n_loads(inputs_csv)[0] / 1000
    standard = n2o_standard_method(inputs_csv, gwp_n2o)
    rows = [("A. DANVA 2012 standard", standard["scope1_t_n2o"])]
    factors = [("B. Danish factor 0.84%", EF_DANISH_PCT), ("C. IPCC 2019 Tier 1", EF_IPCC_PCT)]
    for label, ef in factors:
        t_n2o, _ = n2o_from_emission_factor(inputs_csv, ef, gwp_n2o)
        rows.append((label, t_n2o))
    rows.append(("D. Measured", MEASURED_T_N2O))

    table = pd.DataFrame(rows, columns=["method", "t_n2o"])
    table["ef_percent_n2o_n"] = table["t_n2o"] / N_TO_N2O / n_in_t * 100
    table["t_co2e"] = table["t_n2o"] * gwp_n2o
    table["ratio_to_measured"] = table["t_n2o"] / MEASURED_T_N2O
    return table[["method", "ef_percent_n2o_n", "t_n2o", "t_co2e", "ratio_to_measured"]]


if __name__ == "__main__":
    comparison = compare_methods("data/marselisborg_2019_inputs.csv", gwp_n2o=296)
    print(comparison.round(2).to_string(index=False))
    comparison.to_csv("results/n2o_method_comparison.csv", index=False)
