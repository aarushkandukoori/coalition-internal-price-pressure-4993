# Internal price pressure among independent auto-bidders

A standard-library toy on synthetic data showing how often bidders from one coalition, pacing independently in second-price auctions, set each other's prices, and how that pressure moves their bid multipliers as the coalition grows.

Inspired by Guan et al., On the Coordination of Value-Maximizing Bidders (arXiv:2511.04993). This is a small toy illustration on synthetic data. It is not a reproduction of the paper,
it does not use the paper's data, and it says nothing about the paper's own results.

Project page: https://aarushkandukoori.github.io/coalition-internal-price-pressure-4993/

## Run it

    pip install numpy matplotlib
    python3 src/run_demo.py

It generates its own synthetic data with fixed seeds, runs in under a minute, prints a summary and writes
`results/results.json` and `results/figure.png`. Two runs give identical numbers.

## What it showed (synthetic data, one toy setup)

| result | value |
|---|---|
| Auction rounds per run | 20000 |
| Number of random seeds | 3 |
| Spend share above outside price, 2 bidders, strong (0 to 1) | 0.0383 |
| Spend share above outside price, 8 bidders, strong (0 to 1) | 0.1302 |
| Share of prices set by a colleague, 8 bidders, strong | 0.6385 |
| Late pacing multiplier, 1 bidder, strong outside | 1.257 |
| Late pacing multiplier, 8 bidders, strong outside | 1.1749 |
| Value-to-spend ratio, 8 bidders, strong outside | 0.87 |
| Spend share above outside price, 8 bidders, weak (0 to 1) | 0.4377 |
| Late pacing multiplier, 8 bidders, weak outside | 1.1553 |
| Tool used to draw the figure | builtin |

- In this toy run against the strong outside level (K=4), the share of coalition spend above the outside price grew from 0.038 with 2 bidders to 0.130 with 8 bidders.
- Against the weak outside level (K=1), a colleague set the coalition's price 0.877 of the time with 8 bidders, and 0.438 of coalition spend sat above the outside price.
- The late-round pacing multiplier fell as the coalition grew, from 1.257 with 1 bidder to 1.175 with 8 bidders under the strong outside level.
- The realized value-to-spend ratio also slipped as the coalition grew, from 0.969 with 1 bidder to 0.870 with 8 bidders under the strong outside level.
- These are averages over 3 seeds of 20000 rounds each, on synthetic data the code generates.

## Limits

- This is a toy illustration on seeded synthetic data with uniform values and a made-up outside bid. It uses no real auction data and none of the paper's data.
- It uses only 3 seeds, a single simple pacing rule and a static counterfactual with bids held fixed. It is not a test of the paper's method or results.
- The pacing rule only aims at a Return-on-Spend target. The realized value-to-spend ratio stayed below 1 in most settings, so the constraint is not strictly met.
- It covers only six coalition sizes and two outside levels, so the trends may not hold in other settings.

## Proposal

A one-page proposal for a small follow-up project is in `docs/proposal.pdf`.

## License

MIT. Made by Aarush Kandukoori, Carnegie Mellon University. Contact: akanduko@andrew.cmu.edu
