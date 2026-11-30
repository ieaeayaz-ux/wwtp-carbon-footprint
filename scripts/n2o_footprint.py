"""N2O emissions of a wastewater treatment plant with the standard
Danish emission factors (DANVA 2012, as used in MUDP 2021, Formula 2.1)."""

import pandas as pd

# Emission factors, DANVA (2012), cited in MUDP (2021), pp. 11-12
EF_INFLUENT_KG_N2O_PER_T_N = 4.99     # Scope 1: N2O formed in the plant
EF_EFFLUENT_KG_N2O_PER_KG_N = 0.0157  # Scope 3: N2O formed in the receiving water


def n2o_standard_method(inputs_csv, gwp_n2o):
    # 1. Read the CSV into a table
    data = pd.read_csv(inputs_csv).set_index("parameter")

    # 2. Look up the annual influent N and effluent N values, both in kg N/year
    for name in ["total_n_influent", "total_n_effluent"]:
        if data.loc[name, "unit"] != "kg N/yr":
            raise ValueError(f"{name} must be in kg N/yr, found {data.loc[name, 'unit']}")
    n_in_kg = data.loc["total_n_influent", "value"]
    n_out_kg = data.loc["total_n_effluent", "value"]

    # 3. For Scope 1, convert influent N from kg to tonnes
    n_in_t = n_in_kg / 1000

    # 4. Scope 1 N2O: tonnes N times kg N2O per tonne N, then kg to tonnes
    scope1_t_n2o = n_in_t * EF_INFLUENT_KG_N2O_PER_T_N / 1000

    # 5. Scope 3 N2O: kg N times kg N2O per kg N, then kg to tonnes
    scope3_t_n2o = n_out_kg * EF_EFFLUENT_KG_N2O_PER_KG_N / 1000

    # 6. Convert each N2O result to CO2e with the chosen GWP
    scope1_t_co2e = scope1_t_n2o * gwp_n2o
    scope3_t_co2e = scope3_t_n2o * gwp_n2o

    # 7. Return the four values
    return {
        "scope1_t_n2o": scope1_t_n2o,
        "scope1_t_co2e": scope1_t_co2e,
        "scope3_t_n2o": scope3_t_n2o,
        "scope3_t_co2e": scope3_t_co2e,
    }


if __name__ == "__main__":
    results = n2o_standard_method("data/marselisborg_2019_inputs.csv", gwp_n2o=296)
    for name, value in results.items():
        print(f"{name}: {value:.2f}")
