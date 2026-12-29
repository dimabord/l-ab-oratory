# l(A/B)oratory

Personal open-source learning project by Dima Bordiugov: simulations of A/B test behaviour,
a simulator UI, and LinkedIn posts built on the results. Talk to the author in Russian;
public content (site, posts, code) is in English (proposed, confirm with him).

## Rules
- No employer code, data, metrics or internal cases. Synthetic data only.
- One engine. Studies and UI both use it. Numbers in articles come only from engine runs.
- Every result stores its scenario, seed and engine version.
- Check statistics critically and say when a claim is weak.

## Architecture
scenario.yaml -> engine (sim/) -> (a) full run, 4000+ sims -> charts, post
                              -> (b) Streamlit UI, 500 sims by default, presets, sliders,
                                     YAML download, preset chosen by URL parameter
Static pages in docs/ (GitHub Pages) first, interactive app later.
CUPED, sequential testing, ratio metrics, custom data upload: later.

## State (2026-12-29)
sim/sim.py is a single script: zero-inflated lognormal (conversion 10%, mu 3, sigma 1.5),
Welch, Mann-Whitney, p99 winsorisation + Welch. Output: experiments/01-mann-whitney/results.txt.
Headline: conversion +8% with spend -10% lowers mean revenue by 2.8%, yet Mann-Whitney
is significant "up" in 100% of runs at n=100k per group.
Caveat: p99 is taken over all users, so with 90% zeros it caps the top 10% of buyers.
Robustness (p99.9, other sigma and conversion) is NOT checked yet.
Existing A/B simulators are common; the angle is custom metric distribution + effect shape.

## Next tasks
1. Split sim.py into engine + YAML scenarios; numbers must match results.txt.
2. Five presets: A/A plus four effects.
3. Robustness checks for experiment 01, then one chart.
4. Streamlit UI.

## Naming and licence
Logo l(A/B)oratory, slug l-ab-oratory, shown with "by Dima Bordiugov".
Code MIT, text and figures CC BY 4.0.
