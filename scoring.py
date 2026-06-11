from core.math_utils import implied_prob, expected_value, fractional_kelly


def score_live_edges(df, bankroll=1000):
    df = df.copy()
    df['implied_prob'] = df['odds'].apply(implied_prob)
    df['edge'] = df['model_prob'] - df['implied_prob']
    df['ev'] = df.apply(lambda r: expected_value(r['model_prob'], r['odds']), axis=1)
    df['stake_suggestion'] = df.apply(lambda r: fractional_kelly(r['model_prob'], r['odds'], bankroll), axis=1)
    df['signal'] = df.apply(lambda r: 'BET' if r['model_prob'] >= 0.72 and r['ev'] >= 0.05 and r.get('line_risk', 0.5) < 0.75 else 'PASS', axis=1)
    return df.sort_values(['signal','ev','edge'], ascending=[True, False, False])
