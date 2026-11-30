"""Carbon footprint of Marselisborg WWTP (2019) from the operator's inventory.
Step 1: reproduce the accounting reported in Farago et al. (2022), Table B.3."""

import pandas as pd

# Reported 2019 values in kg CO2e/m3, Farago et al. (2022), Table B.3, column W
REPORTED_KG_CO2E_PER_M3 = {
    "1": 0.09995202269298449,
    "2": 0.05730972638831313,
    "3A": 0.07116073183072395,
    "3B": -0.21907929445645208,
    "net": 0.009359156913383071,
}


def kg_co2e_per_m3(row):
    # The factor must be per the same unit as the amount, e.g. kWh/m3 x kg CO2e/kWh
    amount_unit = row["amount_unit"].split("/")[0]
    ef_result_unit, ef_per_unit = row["ef_unit"].split("/")
    if amount_unit != ef_per_unit:
        raise ValueError(f"{row['item']}: amount in {amount_unit}, factor per {ef_per_unit}")

    value = row["amount_per_m3"] * row["ef"]

    # Factors in t CO2e give t CO2e/m3, so convert to kg; factors in kg CO2e need nothing
    if ef_result_unit == "t CO2e":
        return value * 1000
    if ef_result_unit == "kg CO2e":
        return value
    raise ValueError(f"{row['item']}: unknown factor unit {row['ef_unit']}")


def footprint_by_scope(inventory_csv):
    inventory = pd.read_csv(inventory_csv, dtype={"scope": str})
    inventory["kg_co2e_per_m3"] = inventory.apply(kg_co2e_per_m3, axis=1)
    by_scope = inventory.groupby("scope")["kg_co2e_per_m3"].sum()
    by_scope["net"] = by_scope.sum()
    return inventory, by_scope


from n2o_footprint import MEASURED_T_N2O

# IPCC AR6 WG1 (2021), Table 7.15, GWP100; CH4 here is biogenic (non-fossil)
GWP_AR6 = {"kg CO2e/kg N2O": 273, "kg CO2e/kg CH4": 27}


def measured_n2o_per_m3(inputs_csv):
    # Measured plant N2O (t/yr) divided by the reported influent flow (m3/yr), in kg N2O/m3
    data = pd.read_csv(inputs_csv).set_index("parameter")
    return MEASURED_T_N2O * 1000 / data.loc["flow_influent", "value"]


def scenario_inventory(inventory, scenario, inputs_csv):
    inventory = inventory.copy()
    # S1 onwards: measured plant N2O instead of the DANVA (2012) factor
    if scenario in ["S1", "S2", "S3"]:
        inventory.loc[inventory["item"] == "n2o_plant", "amount_per_m3"] = measured_n2o_per_m3(inputs_csv)
    # S2 onwards: one consistent set of GWPs (AR6) for N2O and CH4
    if scenario in ["S2", "S3"]:
        for ef_unit, gwp in GWP_AR6.items():
            inventory.loc[inventory["ef_unit"] == ef_unit, "ef"] = gwp
    return inventory


def summarise(inventory, scenario, inputs_csv):
    inventory["kg_co2e_per_m3"] = inventory.apply(kg_co2e_per_m3, axis=1)
    by_scope = inventory.groupby("scope")["kg_co2e_per_m3"].sum()
    gross = by_scope["1"] + by_scope["2"] + by_scope["3A"]
    net = gross + by_scope["3B"]
    # S3 reports the gross footprint with avoided emissions separately (GHG Protocol);
    # S0 to S2 report the net, as the operator does
    headline = gross if scenario == "S3" else net
    flow = pd.read_csv(inputs_csv).set_index("parameter").loc["flow_influent", "value"]
    return {
        "scenario": scenario,
        "scope1": by_scope["1"],
        "scope2": by_scope["2"],
        "scope3A": by_scope["3A"],
        "gross_1_2_3A": gross,
        "avoided_3B": by_scope["3B"],
        "net": net,
        "headline_kg_co2e_per_m3": headline,
        "headline_t_co2e_per_yr": headline * flow / 1000,
    }


if __name__ == "__main__":
    inventory_csv = "data/marselisborg_2019_inventory.csv"
    inputs_csv = "data/marselisborg_2019_inputs.csv"

    # Validation: reproduce the operator's scope totals and net
    inventory, by_scope = footprint_by_scope(inventory_csv)
    check = pd.DataFrame({"calculated": by_scope,
                          "reported": pd.Series(REPORTED_KG_CO2E_PER_M3)})
    check["difference"] = check["calculated"] - check["reported"]
    print("Validation, kg CO2e per m3 wastewater, Marselisborg 2019")
    print(check.to_string(float_format=lambda x: f"{x:.6f}"))

    # Scenarios S0 to S3
    base = pd.read_csv(inventory_csv, dtype={"scope": str})
    rows = [summarise(scenario_inventory(base, s, inputs_csv), s, inputs_csv)
            for s in ["S0", "S1", "S2", "S3"]]
    scenarios = pd.DataFrame(rows)
    print()
    print("Scenarios, kg CO2e per m3 (last column t CO2e per year)")
    print(scenarios.round(4).to_string(index=False))
    scenarios.to_csv("results/plant_footprint_scenarios.csv", index=False)
