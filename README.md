# Baseline Monitor
 - By Charlie Said

A leaderboard of the best HYSA rates, updated daily.

<https://charliesaid.github.io/baseline_monitor/>

[![Screenshot of the website front page](images/homepage_ss.png)](https://charliesaid.github.io/baseline_monitor/)

![Update Rates](https://github.com/CharlieSaid/baseline_monitor/actions/workflows/update-rates.yml/badge.svg)

***

## Why
I want to compare HYSA rates, and I don't like using [NerdWallet](https://www.nerdwallet.com/banking/m/standout-high-yield-savings-products) or watching a YouTube video on "the best HYSAs in 2026!".  This website is a simple, stable dashboard showing HYSA rates (updated automatically via GitHub Actions) for long-term monitoring of HYSAs.

One thing that is often left out of HYSA comparisons are [T-Bill ladders](https://www.sofi.com/learn/content/guide-treasury-ladders/) and [money market funds](https://investor.vanguard.com/investment-products/money-markets).  I've included those in this comparison as well.

Since I'm collecting the data daily anyways, I thought it would be cool to show the price history.  The chart can show how each account moves relative to the market, and helps visualize differences in rate. 

## Who this is for
Ultimately, I made this for me, because I like knowing what rate my cash is earning *and* what it could be earning at a different bank.  This project is for anyone with that same inclination.

In more academic terms, providing price transparency for all buyers in a free market increases the competition incentive for sellers.  Millions of Americans overpay for products which underdeliver relative to competing products, simply because they aren't aware of the cheaper, better alternatives.  The more simple, clear comparison we can have between market products, the better those products will become.

## How it works
 - GitHub Actions runs `fetch_rates.py`, which triggers all 23 Python web scrapers. A single failed source no longer blocks publishing the rest.
 - Results get written to `data/rates.json` and `data/history.json`.
 - The webpage is static and loads the data from GitHub.

Since the data is so basic and takes minimal space, I didn't feel a need to use a dedicated database; this architecture is lightweight and simple, appropriate for the scale of this project.

## How to run locally
`python3 fetch_rates.py`, using Python 3.12+.

## Tech Stack
 - Python stdlib
 - HTML/CSS/JS
 - GitHub Actions
 - GitHub Pages
 - Built with Cursor

## Disclaimers
 - This is not financial advice.
 - You are unique and special and should make your own decisions.
 - This project is just providing information.
 - Repo has MIT license.