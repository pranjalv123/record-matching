import argparse

import pandas as pd
import linktransformer as lt
import linktransformer.utils
import os

parser = argparse.ArgumentParser(
    prog='Matching',
    description='Finds mapping between frac.csv and nces.csv files')

parser.add_argument("--openai_model", type=str)
parser.add_argument("--by-district", action="store_true",)
parser.add_argument("--state", type=str, default=None,)

cli_args = parser.parse_args()
if cli_args.openai_model:
    if not (openai_key := os.getenv("OPENAI_API_KEY")):
        raise Exception("OpenAI API key not set.")
    BASE_DIR= "mappings_openai"
    def merge(*args, **kwargs):
        return lt.merge(*args, openai_key=openai_key, model=cli_args.openai_model, **kwargs)
else:
    openai_key = None
    transformer =lt.utils.load_model("all-MiniLM-L6-v2") #'sentence-transformers/all-mpnet-base-v2'
    BASE_DIR = "mappings"
    def merge(*args, **kwargs):
        return lt.merge(*args, model=transformer, **kwargs)
# Load the first CSV file
frac_df_all = pd.read_csv("frac.csv")

# Load the second CSV file
nces_df_all = pd.read_csv("nces.csv")


frac_enrollment="Total Race/Ethnicity"
nces_enrollment="Enroll"


# get a dataframe per state for each df
frac_dfs_by_state = dict([(k.upper(), v) for k, v in frac_df_all.groupby("State Name")])
nces_dfs_by_state = dict([(k.upper(), v) for k, v in nces_df_all.groupby("State")])



os.makedirs(f"{BASE_DIR}", exist_ok=True)
os.makedirs(f"{BASE_DIR}/district", exist_ok=True)
os.makedirs(f"{BASE_DIR}/school", exist_ok=True)
os.makedirs(f"{BASE_DIR}/school_by_district", exist_ok=True)


for state in frac_dfs_by_state.keys():
    if state not in nces_dfs_by_state:
        print(f"State {state} not found in NCES data.")
        continue
    if cli_args.state and state != cli_args.state.upper():
        print(f"Skipping state {state} as it does not match the specified state {cli_args.state}.")
        continue

    # frac has all the variables
    # nces has the variables we want to match
    frac_df = frac_dfs_by_state[state]
    nces_df = nces_dfs_by_state[state]

    frac_districts = frac_df[["Agency Name"]].drop_duplicates()
    nces_districts = nces_df[["Agency Name"]].drop_duplicates()

    merged_districts = merge(nces_districts, frac_districts, merge_type="1:1",
                               on=["Agency Name"], suffixes=(" nces", " frac"))

    merged_districts.to_csv(f"{BASE_DIR}/district/{state}.csv", index=False)

    frac_schools = frac_df[["Agency Name", "School Name", frac_enrollment]].drop_duplicates()
    nces_schools = nces_df[["Agency Name", "School Name", nces_enrollment]].drop_duplicates()

    merged = merge(nces_schools, frac_schools, merge_type="1:1",
                      on=["Agency Name", "School Name"])

    merged["Ratio"] = merged[nces_enrollment] / merged[frac_enrollment]

    merged.to_csv(f"{BASE_DIR}/school/{state}.csv", index=False)

    if cli_args.by_district:
        by_district = []
        for _, district in merged_districts.iterrows():
            print(district)
            frac_district = district["Agency Name frac"]
            nces_district = district["Agency Name nces"]
            frac_rows = frac_df.loc[frac_df["Agency Name"] == frac_district]
            nces_rows = nces_df.loc[nces_df["Agency Name"] == nces_district]

            merged_this_district = merge(nces_rows, frac_rows, merge_type="1:1", suffixes=(" nces", " frac"))
            by_district.append(merged_this_district)
        by_district_df = pd.concat(by_district, ignore_index=True)
        by_district_df["Ratio"] = by_district_df[nces_enrollment] / by_district_df[frac_enrollment]
        by_district_df.to_csv(f"{BASE_DIR}/school_by_district/{state}.csv", index=False)
