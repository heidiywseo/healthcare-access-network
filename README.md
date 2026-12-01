# Healthcare Access Simulator — Philadelphia

Access to mental healthcare remains a significant challenge, particularly for underserved populations. Even when mental health providers are available, patients may face barriers that prevent them from accessing timely care.

This is an interactive map and Python optimization model for exploring outpatient mental healthcare access in Philadelphia. The project examines how provider capacity, insurance, transportation, waiting times and allocation policies affect access and equity.

## Quick start

From the project directory, run:

```bash
python -m pip install -r requirements.txt
python server.py
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765). No npm installation is required. Allow a few seconds for recalculation. If the port is busy, change it in `server.py`.

After editing `engine.py` or `data/`, run `python export_snapshot.py` and restart the server to keep the embedded baseline and live results in sync.

**Without Python:** Open `AccessLab_Map_Preview.html` in a browser to explore the interactive baseline map. Recalculating interventions and using Patient view require the server.

## Using the simulator

The central map shows providers, Census tracts shaded by coverage, and optimized patient assignments (connections represent assignments, not travel routes). Use the left panel to change interventions and select **Recalculate network**. The right panel displays outcomes, group coverage, provider and tract details, and a Patient view for comparing eligible providers. Network tools also explore where additional capacity or new clinics would help most.

## Documentation

- [Data sources and dataset construction](DATASETS.md) — original sources, demographic benchmarks, cohort generation, provider assumptions and geographic inputs.
- [Methodology](METHODOLOGY.md) — data construction, attendance formulas, graph theory, optimization and research sources.
- [Results and intervention analysis](RESULTS.md) — key findings, equity trade-offs, policy comparisons and sensitivity analysis.

## Project structure

- `server.py`, `engine.py` — local API and optimization engine.
- `index.html`, `assets/` — interactive map interface.
- `data/` — provider, cohort and geographic inputs, including precomputed travel times.
- `prepare_*.py`, `export_snapshot.py` — geographic preparation and baseline export scripts.
- `analysis/`, `research/`, `tests/` — experiments, earlier research and reproducibility checks.

**Project context:** This research prototype combines Census geography, transportation networks and directory records with benchmark-calibrated demand and synthetic provider characteristics. The default study area contains 249 tracts within a 5.36-mile radius around the 77 provider records. Results illustrate policy scenarios within that area rather than measured citywide access or live appointment availability.
