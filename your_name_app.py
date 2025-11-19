import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# -----------------------------------------------------------
# LOAD LOCAL DATA (NO INTERNET, NO SSL)
# -----------------------------------------------------------
@st.cache_data
def import_dataset():
    file_path = "parliament.csv"   # <-- LOCAL FILE
    frame_main = pd.read_csv(file_path)
    return frame_main

dataset_raw = import_dataset()

# -----------------------------------------------------------
# CREATE PARTY_BUCKET (Top 5 parties per election year)
# -----------------------------------------------------------
winners_only = dataset_raw[dataset_raw["Position"] == 1]

annual_counts = (
    winners_only.groupby(["YEAR", "PARTY"])
    .size()
    .reset_index(name="TOTAL_WINS")
)

sorted_annual = annual_counts.sort_values(
    by=["YEAR", "TOTAL_WINS"],
    ascending=[True, False]
)

top_five_each_year = sorted_annual.groupby("YEAR").head(5)

# Build lookup set
lookup_pairs = set(zip(top_five_each_year["YEAR"], top_five_each_year["PARTY"]))

def map_party_label(rec):
    return rec["PARTY"] if (rec["YEAR"], rec["PARTY"]) in lookup_pairs else "OTHERS"

dataset_raw["PARTY_BUCKET"] = dataset_raw.apply(map_party_label, axis=1)


# -----------------------------------------------------------
# SIDEBAR FILTERS
# -----------------------------------------------------------
st.sidebar.header("Filter Options")

available_years = sorted(dataset_raw["YEAR"].unique())
available_states = sorted(dataset_raw["STATE"].unique())

chosen_year = st.sidebar.selectbox("Pick a Year", available_years)
chosen_state = st.sidebar.selectbox("Pick a State", available_states)

filtered_slice = dataset_raw[
    (dataset_raw["YEAR"] == chosen_year) &
    (dataset_raw["STATE"] == chosen_state)
]

st.title("Election Explorer Dashboard")


# -----------------------------------------------------------
# ROW 1 — TOP 10 PARTIES (Bar Chart)
# -----------------------------------------------------------
st.subheader("Top 10 Parties Based on Winning Seats")

wins_subset = filtered_slice[filtered_slice["Position"] == 1]

party_rank = (
    wins_subset.groupby("PARTY")
    .size()
    .sort_values(ascending=False)
    .head(10)
)

fig_bar, axis_bar = plt.subplots(figsize=(10, 5))
axis_bar.bar(party_rank.index, party_rank.values)
axis_bar.set_title(f"Winning Parties in {chosen_year} - {chosen_state}")
axis_bar.set_xlabel("Party")
axis_bar.set_ylabel("Seat Count")
plt.xticks(rotation=45)

st.pyplot(fig_bar)


# -----------------------------------------------------------
# ROW 2 — BOX PLOT USING SEABORN
# -----------------------------------------------------------
st.subheader("Vote Percentage Distribution by PARTY_BUCKET")

frame_box = filtered_slice.copy()
frame_box["VOTE_PCT"] = frame_box["VOTES"] / frame_box["ELECTORS"] * 100

fig_box, axis_box = plt.subplots(figsize=(10, 5))
sns.boxplot(
    data=frame_box,
    x="PARTY_BUCKET",
    y="VOTE_PCT",
    ax=axis_box
)

axis_box.set_title("Vote % Spread Across Party Categories")
axis_box.set_xlabel("Party Group")
axis_box.set_ylabel("Vote Percentage (%)")
plt.xticks(rotation=45)

st.pyplot(fig_box)




