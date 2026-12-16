import streamlit as st
from utils import load_data, summary

df = load_data()
year = df.order_year.max()
current = df[df.order_year == year].copy()
current['discounted'] = current.discount > 0
groups = summary(current, 'discounted').set_index('discounted')
share = groups.loc[True, 'sales'] / current.sales.sum()
margin = groups.loc[True, 'margin']
full_price = groups.loc[False, 'margin']
gap = 100 * (margin - full_price)
loss_lines = (current.profit < 0).sum()

st.title('How do discounts affect profit?')
st.caption(f'{year} · Discounted lines have a discount above zero. Full-price margin was {full_price:.1%}. The gap is in percentage points (pp).')
a, b, c = st.columns(3)
a.metric('Share of sales at a discount', f'{share:.1%}', border=True)
b.metric('Margin on discounted lines', f'{margin:.1%}', f'{gap:+.1f} pp vs full price',
         delta_color='orange' if gap < 0 else 'blue', border=True)
c.metric('Loss-making order lines', f'{loss_lines:,}', border=True)
