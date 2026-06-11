def implied_prob(odds: float) -> float:
    odds = float(odds)
    if odds > 0:
        return 100 / (odds + 100)
    return -odds / (-odds + 100)


def payout_multiplier(odds: float) -> float:
    odds = float(odds)
    if odds > 0:
        return odds / 100
    return 100 / abs(odds)


def expected_value(model_prob: float, odds: float) -> float:
    b = payout_multiplier(odds)
    return (model_prob * b) - (1 - model_prob)


def fractional_kelly(prob: float, odds: float, bankroll: float, fraction: float = 0.25, cap: float = 0.05) -> float:
    b = payout_multiplier(odds)
    q = 1 - prob
    full_kelly = ((b * prob) - q) / b
    stake_pct = max(full_kelly * fraction, 0)
    stake_pct = min(stake_pct, cap)
    return round(bankroll * stake_pct, 2)
