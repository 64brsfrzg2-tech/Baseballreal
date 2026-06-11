import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from utils.data_loader import load_csv
from engine.scoring import score_live_edges
from core.math_utils import implied_prob, payout_multiplier

st.set_page_config(page_title='MLB Research Dashboard', page_icon='⚾', layout='wide')

st.markdown('''
<style>
.block-container {padding-top: 1rem; padding-left: 0.75rem; padding-right: 0.75rem;}
[data-testid="stMetricValue"] {font-size: 1.35rem;}
.card {border: 1px solid #ddd; border-radius: 14px; padding: 12px; margin-bottom: 10px;}
.small {font-size: 0.9rem; color: #666;}
</style>
''', unsafe_allow_html=True)

st.title('⚾ MLB Research Dashboard')
st.caption('Mobile-first model research cockpit: live edge board, backtesting, CLV, risk, and diagnostics.')

page = st.sidebar.radio('Section', ['Live Edge Board', 'Backtest', 'CLV Tracker', 'Risk / Bankroll', 'Model Diagnostics'])
bankroll = st.sidebar.number_input('Bankroll', min_value=10.0, value=1000.0, step=50.0)

if page == 'Live Edge Board':
    st.subheader('🔥 Live Edge Board')
    df = load_csv('live_edges.csv')
    if df.empty:
        st.warning('No live_edges.csv found.')
    else:
        scored = score_live_edges(df, bankroll)
        min_ev = st.slider('Minimum EV', 0.0, 0.30, 0.05, 0.01)
        min_prob = st.slider('Minimum model probability', 0.50, 0.95, 0.72, 0.01)
        view = scored[(scored['ev'] >= min_ev) & (scored['model_prob'] >= min_prob)]
        c1, c2, c3 = st.columns(3)
        c1.metric('Qualified plays', len(view[view['signal']=='BET']))
        c2.metric('Best EV', f"{scored['ev'].max()*100:.1f}%")
        c3.metric('Avg Edge', f"{scored['edge'].mean()*100:.1f}%")
        for _, r in view.iterrows():
            badge = '🟢 BET' if r['signal'] == 'BET' else '⚪ PASS'
            st.markdown(f"""
<div class='card'>
<h3>{badge} — {r['player']} {r['prop']}</h3>
<div class='small'>{r['team']} vs {r['opponent']} | {r['book']}</div>
<b>Odds:</b> {int(r['odds'])} &nbsp; <b>Model:</b> {r['model_prob']*100:.1f}% &nbsp; <b>Implied:</b> {r['implied_prob']*100:.1f}%<br>
<b>EV:</b> {r['ev']*100:.1f}% &nbsp; <b>Edge:</b> {r['edge']*100:.1f}% &nbsp; <b>CLV:</b> {r['clv']*100:.1f}%<br>
<b>Risk:</b> {r['line_risk']:.2f} &nbsp; <b>Suggested stake:</b> ${r['stake_suggestion']:.2f}
</div>
""", unsafe_allow_html=True)
        st.dataframe(scored, use_container_width=True)

elif page == 'Backtest':
    st.subheader('📈 Backtest')
    df = load_csv('backtest_results.csv')
    if df.empty:
        st.warning('No backtest_results.csv found.')
    else:
        df = df.copy()
        df['implied_prob'] = df['odds'].apply(implied_prob)
        df['edge'] = df['model_prob'] - df['implied_prob']
        df['profit_units'] = df.apply(lambda r: payout_multiplier(r['odds']) if r['actual_result'] == 1 else -1, axis=1)
        df['equity'] = bankroll + df['profit_units'].cumsum() * (bankroll * 0.01)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric('Bets', len(df))
        c2.metric('Win rate', f"{(df['actual_result'].mean()*100):.1f}%")
        c3.metric('ROI units', f"{df['profit_units'].sum():.2f}")
        c4.metric('Avg edge', f"{df['edge'].mean()*100:.1f}%")
        fig = px.line(df, x='date', y='equity', title='Hypothetical Equity Curve')
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df, use_container_width=True)

elif page == 'CLV Tracker':
    st.subheader('📉 CLV Tracker')
    df = load_csv('clv_history.csv')
    if df.empty:
        st.warning('No clv_history.csv found.')
    else:
        df = df.copy()
        df['clv'] = df['closing_prob'] - df['entry_prob']
        c1, c2 = st.columns(2)
        c1.metric('Average CLV', f"{df['clv'].mean()*100:.2f}%")
        c2.metric('Positive CLV rate', f"{(df['clv'].gt(0).mean()*100):.1f}%")
        fig = px.bar(df, x='player', y='clv', title='CLV by Bet')
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df, use_container_width=True)

elif page == 'Risk / Bankroll':
    st.subheader('💳 Risk / Bankroll')
    df = load_csv('live_edges.csv')
    if df.empty:
        st.warning('No live_edges.csv found.')
    else:
        scored = score_live_edges(df, bankroll)
        bets = scored[scored['signal'] == 'BET']
        exposure = bets['stake_suggestion'].sum()
        c1, c2, c3 = st.columns(3)
        c1.metric('Total suggested exposure', f"${exposure:.2f}")
        c2.metric('Exposure %', f"{(exposure/bankroll*100):.1f}%")
        c3.metric('Max single stake', f"${bets['stake_suggestion'].max() if len(bets) else 0:.2f}")
        fig = px.pie(bets, names='player', values='stake_suggestion', title='Stake Allocation') if len(bets) else None
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        st.dataframe(bets, use_container_width=True)

else:
    st.subheader('🧠 Model Diagnostics')
    df = load_csv('model_weights.csv')
    if df.empty:
        st.warning('No model_weights.csv found.')
    else:
        fig = px.bar(df, x='model', y='weight', title='Current Ensemble Weights')
        st.plotly_chart(fig, use_container_width=True)
        fig2 = px.scatter(df, x='avg_clv', y='roi', size='weight', hover_name='model', title='Model Performance: CLV vs ROI')
        st.plotly_chart(fig2, use_container_width=True)
        st.dataframe(df, use_container_width=True)
