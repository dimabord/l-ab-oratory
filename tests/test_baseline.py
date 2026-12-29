"""Every number in results.txt must be reproduced exactly by the current code."""
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import sim

RESULTS = Path(__file__).parents[1] / "experiments/01-mann-whitney/results.txt"


def test_results_txt_is_reproduced():
    # Rows are independent (each has its own generator), so run them in parallel.
    jobs = [(name, n) for n in sim.SIZES for name in sim.scen]
    workers = max(1, (os.cpu_count() or 2) - 2)
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(sim.run_row, *zip(*jobs)))

    expected = []
    for i, n in enumerate(sim.SIZES):
        expected += ["", f"=== n per group = {n}, sims = {sim.SIMS}, baseline ARPU = {sim.base:.2f}"]
        expected += rows[i * len(sim.scen):(i + 1) * len(sim.scen)]
    assert RESULTS.read_text().splitlines() == expected
