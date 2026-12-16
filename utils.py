from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

BLUE, ORANGE = '#1967A6', '#CE5812'
SCALE = [ORANGE, 'white', BLUE]
CODES = dict(zip(
    'Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|District of Columbia|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming'.split('|'),
    'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split(),
    strict=True
))


@st.cache_data
def load_data():
    path = Path(__file__).resolve().parents[1] / 'data' / 'superstore.csv'
    df = pd.read_csv(path, encoding='cp1252', parse_dates=['Order Date', 'Ship Date'],
                     date_format='%m/%d/%Y', dtype={'Postal Code': str})
    df.columns = df.columns.str.lower().str.replace('[ -]', '_', regex=True)
    df['order_year'] = df.order_date.dt.year
    df['month'] = df.order_date.dt.month
    df['state_code'] = df.state.map(CODES)
    return df


def summary(df, keys):
    totals = df.groupby(keys).agg(sales=('sales', 'sum'), profit=('profit', 'sum'),
                                  orders=('order_id', 'nunique'))
    totals['margin'] = totals.profit / totals.sales.replace(0, float('nan'))
    return totals.reset_index()


def bars(table, group, metric, title, height=390):
    data = table.sort_values(metric)
    fmt = '.1%' if metric == 'margin' else '$,.0f'
    fig = px.bar(data, x=metric, y=group, orientation='h', title=title, height=height)
    fig.update_traces(marker_color=[BLUE if v >= 0 else ORANGE for v in data[metric]],
                      texttemplate='%{x:' + fmt + '}', textposition='outside',
                      cliponaxis=False, hovertemplate='%{y} · %{x:' + fmt + '}<extra></extra>')
    fig.update_xaxes(title=None, tickformat=fmt, zeroline=True, zerolinecolor='#9099A3')
    fig.update_yaxes(title=None, automargin=True)
    fig.update_layout(margin=dict(l=75, r=80, b=35, t=60), bargap=.42)
    st.plotly_chart(fig, width='stretch', theme=None)
