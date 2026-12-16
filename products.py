import streamlit as st
import plotly.express as px
from utils import load_data, summary, bars, SCALE

df = load_data()
year = df.order_year.max()
current = df[df.order_year == year]
st.title('Which products make and lose money?')
st.caption(f'{year} · Losses are calculated after combining all sales within each sub-category.')
sub = summary(current, 'sub_category')
loss = sub[sub.profit < 0].sort_values('profit')
a, b, c = st.columns(3)
a.metric('Loss-making sub-categories', f'{len(loss)} of {len(sub)}', border=True)
b.metric('Profit lost', f'${-loss.profit.sum():,.0f}', border=True)
c.metric('Biggest loss', loss.iloc[0].sub_category if len(loss) else 'None', border=True)
first, second = st.tabs(['Sub-categories', 'Category × region'])
with first:
    bars(sub, 'sub_category', 'profit', f'Profit by sub-category, {year}', 600)
with second:
    grid = summary(current, ['category', 'region']).pivot(index='category', columns='region', values='margin')
    fig = px.imshow(grid, text_auto='.1%', aspect='auto', color_continuous_scale=SCALE,
                    color_continuous_midpoint=0, title=f'Profit margin by category and region, {year}')
    fig.update_layout(coloraxis_colorbar_tickformat='.0%', xaxis_title=None, yaxis_title=None)
    st.plotly_chart(fig, width='stretch', theme=None)
