"""Toy illustration on synthetic data. Independent pacing bidders in one coalition.

N coalition bidders with i.i.d. uniform(0, 1) values take part in repeated
second-price auctions against one synthetic outside top bid per round. Each
coalition bidder is a value maximizer with a Return-on-Spend (RoS) target of 1
and paces itself with a simple dual-gradient rule (the toy's own choice).

    bid = m * value,   m = 1 + 1 / mu   (so m > 1 means overbidding)
    after a win:  mu <- clip(mu - eta * (value - price), MU_MIN, MU_MAX)

The diagnostic is about the PROBLEM of independent bidding inside a coalition.
When the coalition wins, how often was the price set by a colleague rather
than by the outside bid, and how much of the coalition's spend sits above the
outside price? The excess is a static counterfactual with all bids held fixed.
It is not a prediction of what any other bidding scheme would produce.

All sizes, distributions and step sizes are the toy's own choices.
Inspired by Guan et al., On the Coordination of Value-Maximizing Bidders
(arXiv:2511.04993). Uses only the Python standard library.
"""
import random

MU_MIN = 0.1   # caps the multiplier at 1 + 1/0.1 = 11
MU_MAX = 10.0  # floors the multiplier at 1 + 1/10 = 1.1
OUTSIDE_SCALE = 1.5  # outside top bid = 1.5 * max of K uniform(0, 1) draws


def run_independent(n_bidders, k_outside, horizon, seed, eta=0.05):
    """Simulate one seeded run of independent pacing bidders.

    Toy illustration on synthetic data. Returns a flat dict of diagnostics.
      win_rate       fraction of rounds the coalition wins
      colleague_set  fraction of coalition wins whose price came from a colleague
      excess_share   (sum of price minus outside bid) / total coalition spend
      late_mult      mean bid multiplier over the second half of the run
      ros_ratio      total coalition value / total coalition spend
      value_rate     coalition value per round
    """
    rng = random.Random(seed)
    mu = [1.0] * n_bidders  # start at multiplier 2
    wins = 0
    colleague_wins = 0
    spend = 0.0
    excess = 0.0
    value = 0.0
    late_sum = 0.0
    late_count = 0
    half = horizon // 2
    idx = range(n_bidders)

    for t in range(horizon):
        vals = [rng.random() for _ in idx]
        outside = OUTSIDE_SCALE * max(rng.random() for _ in range(k_outside))
        mults = [1.0 + 1.0 / m for m in mu]
        bids = [mults[i] * vals[i] for i in idx]

        if t >= half:
            late_sum += sum(mults) / n_bidders
            late_count += 1

        top = max(idx, key=bids.__getitem__)
        second = max((bids[i] for i in idx if i != top), default=0.0)
        if bids[top] <= outside:
            continue  # outside wins, no coalition payment, no update

        price = max(outside, second)  # second-price rule
        wins += 1
        spend += price
        value += vals[top]
        if second > outside:
            colleague_wins += 1
            excess += second - outside

        # Dual step for the winner only. Losers have zero gradient.
        slack = vals[top] - price
        mu[top] = min(MU_MAX, max(MU_MIN, mu[top] - eta * slack))

    return {
        "win_rate": wins / horizon,
        "colleague_set": colleague_wins / wins if wins else 0.0,
        "excess_share": excess / spend if spend > 0 else 0.0,
        "late_mult": late_sum / late_count if late_count else 0.0,
        "ros_ratio": value / spend if spend > 0 else 0.0,
        "value_rate": value / horizon,
    }


def sweep(sizes, outside_ks, horizon, reps, base_seed=2026):
    """Average run_independent over `reps` fixed seeds for each (N, K) pair.

    Toy illustration on synthetic data. Returns {(N, K): metrics dict}.
    """
    table = {}
    for n in sizes:
        for k in outside_ks:
            runs = [
                run_independent(n, k, horizon, seed=base_seed + 1000 * n + 10 * k + r)
                for r in range(reps)
            ]
            table[(n, k)] = {key: sum(r[key] for r in runs) / reps for key in runs[0]}
    return table
