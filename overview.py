import streamlit as st
import plotly.express as px
from utils import load_data, summary, bars, BLUE, SCALE

df = load_data()
year = int(df.order_year.max())
current = df[df.order_year == year]
annual = summary(df, 'order_year').set_index('order_year')
monthly = summary(df, ['order_year', 'month'])
recent = monthly[monthly.order_year == year]
st.title('How is the business performing?')
st.caption(f'{year} compared with {year-1} · Monthly trends in each card · Margin is total profit divided by total sales.')
for col, key, fmt in zip(st.columns(4), ['sales', 'profit', 'margin', 'orders'],
                         ['$,.0f', '$,.0f', '.1%', ',.0f']):
    value = annual.loc[year, key]
    old = annual.loc[year-1, key]
    delta = f'{(value-old)*100:+.1f} pp' if key == 'margin' else f'{value/old-1:+.1%}'
    label = '$' + format(value, ',.0f') if fmt.startswith('$') else format(value, fmt)
    col.metric(key.title(), label, f'{delta} vs {year-1}', border=True,
               chart_data=recent[key], chart_type='area',
               delta_color='orange' if value < old else 'blue')

time, where, who = st.tabs(['Over time', 'Where', 'Who'])
with time:
    trend = monthly[monthly.order_year >= year-1].copy()
    trend['Year'] = trend.order_year.astype(str)
    for col, metric in zip(st.columns(2), ['sales', 'margin']):
        fig = px.line(trend, x='month', y=metric, color='Year', markers=True,
                      color_discrete_sequence=['#939CA7', BLUE],
                      title=f'Monthly {metric}, {year-1} and {year}')
        fig.update_xaxes(title=None, tickvals=list(range(1,13)),
                         ticktext='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())
        fig.update_yaxes(title=None, tickformat='.0%' if metric == 'margin' else '$,.0f')
        fig.update_layout(legend=dict(orientation='h', title=None))
        col.plotly_chart(fig, width='stretch')

with where:
    left, right = st.columns([3, 2])
    with left:
        states = summary(current, ['state', 'state_code'])
        limit = states.margin.abs().max()
        fig = px.choropleth(states, locations='state_code', locationmode='USA-states',
                            scope='usa', color='margin', hover_name='state',
                            color_continuous_scale=SCALE, range_color=(-limit, limit),
                            title=f'Profit margin by state, {year}', height=390)
        fig.update_traces(hovertemplate='<b>%{hovertext}</b><br>Margin %{z:.1%}<extra></extra>')
        fig.update_geos(showland=True, landcolor='#E0E4E8', bgcolor='rgba(0,0,0,0)')
        fig.update_layout(margin=dict(l=0, r=0, t=60, b=5),
                          coloraxis_colorbar=dict(orientation='h', title=None,
                                                   tickformat='.0%', thickness=12, len=.8))
        st.plotly_chart(fig, width='stretch', theme=None)
        st.caption('Orange indicates a loss, white is zero and blue indicates a profit. Grey states have no sales records.')
    with right:
        bars(summary(current, 'region'), 'region', 'margin', f'Profit margin by region, {year}')

with who:
    left, right = st.columns([3, 2])
    with left:
        top = summary(current, 'customer_name').nlargest(10, 'profit')
        bars(top, 'customer_name', 'profit', f'Top 10 customers by profit, {year}', 460)
    with right:
        bars(summary(current, 'segment'), 'segment', 'margin', f'Profit margin by segment, {year}', 460)
