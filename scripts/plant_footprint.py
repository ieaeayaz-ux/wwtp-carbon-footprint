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


if __name__ == "__main__":
    inventory, by_scope = footprint_by_scope("data/marselisborg_2019_inventory.csv")
    check = pd.DataFrame({"calculated": by_scope,
                          "reported": pd.Series(REPORTED_KG_CO2E_PER_M3)})
    check["difference"] = check["calculated"] - check["reported"]
    print("kg CO2e per m3 wastewater, Marselisborg 2019")
    print(check.to_string(float_format=lambda x: f"{x:.6f}"))
