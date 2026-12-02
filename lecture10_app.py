from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="CO₂ emissions explorer", page_icon="🌍", layout="wide")


@st.cache_data
def load_data(path):
    return pd.read_csv(path).sort_values(["Country", "Year"])


root = Path(__file__).resolve().parent
paths = [folder / "data" / "co2_emissions.csv" for folder in (root, root.parent)]
source = next((path for path in paths if path.is_file()), None)
if source is None:
    st.error("Upload the data folder from the project ZIP alongside lecture10_app.py.")
    st.stop()
df = load_data(source)
st.title("CO₂ emissions explorer")
st.caption("Compare annual emissions across countries and track how their combined total changes.")
with st.sidebar:
    st.header("Filters")
    region = st.selectbox("Region", ["All regions", *sorted(df.Region.dropna().unique())])
    pool = df if region == "All regions" else df[df.Region == region]
    options = sorted(pool.Country.unique())
    defaults = [name for name in ["China", "United States", "India"] if name in options]
    countries = st.multiselect("Countries", options, default=defaults or options[:3])
    lo, hi = int(df.Year.min()), int(df.Year.max())
    years = st.slider("Year range", lo, hi, (max(lo, min(2000, hi)), max(lo, min(2022, hi)))) if lo < hi else (lo, hi)
    metric = st.radio("Chart metric", ["Total emissions", "Emissions per person"])

if not countries:
    st.info("Choose at least one country in the sidebar.")
    st.stop()

first, last = years
selection = pool[pool.Country.isin(countries) & pool.Year.between(first, last)]
annual = selection.pivot(index="Year", columns="Country", values="CO2_Mt")
start, end = annual.reindex(index=[first, last], columns=countries).to_numpy()
baseline, total = start.sum(), end.sum()
valid_change = pd.notna(total) and pd.notna(baseline) and baseline != 0
leaders = [c for c, v in zip(countries, end) if pd.notna(total) and v == max(end)]
st.subheader("Emissions summary")
a, b, c = st.columns(3)
a.metric(f"Total CO₂ · {last}", f"{total:,.2f} Mt" if pd.notna(total) else "N/A", border=True)
b.metric(f"Change · {first} to {last}", f"{100 * (total / baseline - 1):+.1f}%" if valid_change else "N/A", border=True)
c.metric(f"Highest emitter · {last}", ", ".join(leaders) or "N/A", border=True)
if not valid_change:
    st.caption("Percentage change needs data for every selected country in both years and a nonzero starting total.")
if selection.empty:
    st.info("No observations in this range.")
    st.stop()

col, unit = ("CO2_Mt", "Million tonnes of CO₂") if metric == "Total emissions" else ("CO2_per_capita", "Tonnes of CO₂ per person")
colors = {name: px.colors.qualitative.Safe[i % 11] for i, name in enumerate(countries)}
labels = {col: unit}
left, right = st.columns([3, 2])
with left:
    st.subheader("Emissions over time")
    fig = px.line(selection, x="Year", y=col, color="Country", color_discrete_map=colors, labels=labels, markers=first == last)
    fig.update_layout(legend=dict(orientation="h", title_text=""), hovermode="x unified")
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader(f"Country ranking · {last}")
    ranking = selection[selection.Year == last].dropna(subset=[col]).sort_values(col)
    if ranking.empty:
        st.info("No reported values for the end year.")
    else:
        fig = px.bar(ranking, x=col, y="Country", color="Country", color_discrete_map=colors, labels=labels, orientation="h")
        fig.update_layout(showlegend=False, yaxis=dict(title=None, categoryorder="array", categoryarray=ranking.Country.tolist()))
        st.plotly_chart(fig, width="stretch")
st.caption("Mt = million tonnes. Source · [Our World in Data CO₂ dataset](https://github.com/owid/co2-data)")
