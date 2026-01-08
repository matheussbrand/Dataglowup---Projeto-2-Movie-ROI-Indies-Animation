import streamlit as st
import pandas as pd
import numpy as np
import json
import altair as alt

# ---------------------------------
# Page config
# ---------------------------------
st.set_page_config(
    page_title="Indies Take Down Giants | Movie ROI",
    layout="wide"
)

# ---------------------------------
# Sticky sidebar
# ---------------------------------
st.markdown(
    """
    <style>
        section[data-testid="stSidebar"] {
            position: fixed;
            top: 0;
            height: 100%;
        }
        section[data-testid="stSidebar"] > div {
            overflow-y: auto;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------------------------
# Load movies
# ---------------------------------
@st.cache_data
def load_movies():
    df = pd.read_csv("data/processed/movies_roi_clean.csv")

    def extract_genres(value):
        try:
            genres = json.loads(value.replace("'", '"'))
            return [g["name"] for g in genres]
        except:
            return []

    df["genre_tags"] = df["main_genre"].apply(extract_genres)
    df["main_genre_clean"] = df["genre_tags"].apply(
        lambda x: x[0] if len(x) > 0 else "Unknown"
    )
    return df


@st.cache_data
def load_cast():
    credits = pd.read_csv("data/raw/tmdb_5000_credits.csv")
    credits["cast_size"] = credits["cast"].apply(
        lambda x: len(json.loads(x)) if isinstance(x, str) else 0
    )
    return credits[["title", "cast_size"]]


movies = load_movies()
cast = load_cast()

# ---------------------------------
# Merge
# ---------------------------------
df = movies.merge(
    cast,
    left_on="original_title",
    right_on="title",
    how="left"
)

df["cast_size"] = df["cast_size"].fillna(0)

# ---------------------------------
# Core metrics (HONEST)
# ---------------------------------
df["roi"] = ((df["revenue"] - df["budget"]) / df["budget"]) * 100
df["profit"] = df["revenue"] - df["budget"]

# Buckets for storytelling
df["budget_bucket"] = pd.cut(
    df["budget"],
    bins=[0, 5e6, 20e6, 100e6, df["budget"].max()],
    labels=["Low (<5M)", "Mid (5–20M)", "High (20–100M)", "Extreme (100M+)"]
)

df["cast_bucket"] = pd.cut(
    df["cast_size"],
    bins=[0, 5, 15, 40, df["cast_size"].max()],
    labels=["Very Small", "Small", "Medium", "Large"]
)

# ---------------------------------
# Sidebar — filters
# ---------------------------------
st.sidebar.title("🎬 Filters")

year_range = st.sidebar.slider(
    "Release Year",
    int(df["year"].min()),
    int(df["year"].max()),
    (2000, int(df["year"].max()))
)

film_type = st.sidebar.multiselect(
    "Film Type",
    df["film_type"].unique(),
    df["film_type"].unique()
)

all_genres = sorted(
    {g for sub in df["genre_tags"] for g in sub}
)

genre_filter = st.sidebar.multiselect(
    "Genre Tags",
    all_genres,
    default=all_genres
)

df = df[
    (df["year"].between(*year_range)) &
    (df["film_type"].isin(film_type)) &
    (df["genre_tags"].apply(lambda tags: any(g in tags for g in genre_filter)))
]

# ---------------------------------
# STORY INTRO
# ---------------------------------
st.title("🎬 Indies Take Down Giants")
st.subheader("A data-driven story of efficiency vs scale")

st.markdown(
    """
Hollywood celebrates **how much money movies make**.  
This dashboard focuses on **how efficiently they make it**.

When ROI replaces box office as the main metric,
a clear pattern emerges:
### **small films consistently outperform big ones**
"""
)

# ---------------------------------
# KPIs (ROBUST)
# ---------------------------------
c1, c2, c3 = st.columns(3)

c1.metric("Median ROI (%)", f"{df['roi'].median():.1f}%")
c2.metric("Median Budget ($)", f"${df['budget'].median():,.0f}")
c3.metric("Median Cast Size", f"{df['cast_size'].median():.0f}")

# ---------------------------------
# 1️⃣ ROI DISTRIBUTION — WHO REALLY WINS?
# ---------------------------------
st.subheader("📊 ROI Distribution by Film Type")

roi_dist = (
    alt.Chart(df)
    .mark_boxplot()
    .encode(
        x="film_type:N",
        y="roi:Q"
    )
)

st.altair_chart(roi_dist, use_container_width=True)

st.caption(
    "Blockbusters show higher variance and lower median ROI. "
    "Indies dominate the upper efficiency range."
)

# ---------------------------------
# 2️⃣ ROI vs BUDGET (LOG SCALE)
# ---------------------------------
st.subheader("💰 ROI vs Budget")

roi_budget = (
    alt.Chart(df)
    .mark_circle(opacity=0.6)
    .encode(
        x=alt.X("budget:Q", scale=alt.Scale(type="log")),
        y="roi:Q",
        color="film_type:N",
        tooltip=["original_title", "budget", "roi"]
    )
)

st.altair_chart(roi_budget, use_container_width=True)

st.caption(
    "ROI decays as budget increases — evidence of diminishing returns."
)

# ---------------------------------
# 3️⃣ ROI by BUDGET BUCKET
# ---------------------------------
st.subheader("📉 ROI by Budget Size")

roi_budget_bucket = (
    df.groupby("budget_bucket")["roi"]
    .median()
    .reset_index()
)

st.bar_chart(roi_budget_bucket, x="budget_bucket", y="roi")

# ---------------------------------
# 4️⃣ ROI vs CAST SIZE
# ---------------------------------
st.subheader("🎭 ROI vs Cast Size")

roi_cast = (
    alt.Chart(df)
    .mark_circle(opacity=0.6)
    .encode(
        x="cast_size:Q",
        y="roi:Q",
        color="film_type:N",
        tooltip=["original_title", "cast_size", "roi"]
    )
)

st.altair_chart(roi_cast, use_container_width=True)

st.caption(
    "Efficiency collapses as casts grow larger."
)

# ---------------------------------
# 5️⃣ ROI by CAST BUCKET
# ---------------------------------
st.subheader("🎭 ROI by Cast Size Group")

roi_cast_bucket = (
    df.groupby("cast_bucket")["roi"]
    .median()
    .reset_index()
)

st.bar_chart(roi_cast_bucket, x="cast_bucket", y="roi")

# ---------------------------------
# 6️⃣ PROFIT vs ROI (THE TRAP)
# ---------------------------------
st.subheader("⚠️ Profit vs ROI")

profit_roi = (
    alt.Chart(df)
    .mark_circle(opacity=0.6)
    .encode(
        x="profit:Q",
        y="roi:Q",
        color="film_type:N",
        tooltip=["original_title", "profit", "roi"]
    )
)

st.altair_chart(profit_roi, use_container_width=True)

st.caption(
    "Blockbusters generate profit but destroy efficiency."
)

# ---------------------------------
# INVESTMENT SIMULATOR
# ---------------------------------
st.subheader("🎮 Investment Simulator")

budget_sim = st.slider("Investment Budget ($)", 100_000, 100_000_000, 5_000_000)
genre_sim = st.selectbox("Genre", all_genres)
type_sim = st.selectbox("Film Type", df["film_type"].unique())

sim_df = df[
    (df["genre_tags"].apply(lambda tags: genre_sim in tags)) &
    (df["film_type"] == type_sim)
]

expected_roi = sim_df["roi"].median()
expected_profit = budget_sim * expected_roi / 100

st.metric("Expected ROI (%)", f"{expected_roi:.1f}%")
st.metric("Expected Profit ($)", f"${expected_profit:,.0f}")

# ---------------------------------
# FINAL TAKEAWAY
# ---------------------------------
st.markdown("---")
st.subheader("🏁 Final Insight")

st.markdown(
    """
- Scale increases revenue, not efficiency  
- Budget and cast size introduce diminishing returns  
- Indie films dominate the efficiency frontier  

### **Hollywood builds giants. Indies expose their weakness.**
"""
)
