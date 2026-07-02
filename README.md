# InfectioTrace 🦠

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red)
![Mesa](https://img.shields.io/badge/Mesa-Agent--Based%20Modeling-orange)
![License](https://img.shields.io/badge/License-MIT-green)

**InfectioTrace** is an interactive disease-outbreak surveillance and simulation dashboard. It models individual patients as autonomous agents, diagnoses them from reported symptoms, and automatically detects geographic outbreak clusters using density-based spatial clustering — all visualized on an interactive map.

## What It Does

1. **Agent-based patient modeling** — each patient record (age, gender, symptoms, location, date) becomes an autonomous agent in a [Mesa](https://mesa.readthedocs.io/) simulation.
2. **Symptom-based diagnosis** — agents are diagnosed against a knowledge base of 8 diseases (COVID-19, Dengue, Malaria, Typhoid, Influenza, Cholera, Tuberculosis, Common Cold) using a weighted symptom-overlap scoring model with penalties for unrelated symptoms.
3. **Outbreak cluster detection** — diagnosed cases are clustered geographically per-disease using **DBSCAN** over a precomputed **Haversine distance matrix** (real great-circle distances, not naive Euclidean), surfacing outbreak clusters with center coordinates, radius, affected states, and date ranges.
4. **Interactive geospatial dashboard** — a Streamlit app renders all patients and detected clusters on a 2D map (via `pydeck`), plus analytics tabs (disease distribution, geographic impact, per-cluster patient tables).
5. **Synthetic data generation** — built-in generator can produce realistic clustered outbreak data across Indian states for testing and demos, or you can upload your own CSV.

## Preview

Example output — sample dataset (50 synthetic patients), showing two automatically detected outbreak clusters (COVID-19 and Dengue) circled in red:

![Outbreak Detection Preview](docs/outbreak_detection_preview.png)

The full app additionally provides an interactive map (zoom/pan/click for patient-level detail), disease distribution charts, geographic impact charts, and a per-cluster patient breakdown table.

## Repository Structure

```
.
├── app.py                          # Streamlit dashboard (UI, map, charts)
├── simple_model.py                 # Mesa ABM: SimplePatient agent + InfectioTraceModel
│                                    #   (diagnosis engine + DBSCAN cluster detection)
├── models.py                       # Synthetic patient data generator
├── config.py                       # Disease knowledge base, symptoms, model parameters
├── utils.py                        # Haversine distance & geospatial helper functions
├── data/
│   └── sample_data.csv             # 50-patient demo dataset
├── docs/
│   └── outbreak_detection_preview.png
├── requirements.txt
└── LICENSE
```

## Running It

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then, in the sidebar:
- **Use Sample Data** — loads `data/sample_data.csv` for an instant demo
- **Generate New Data** — creates a fresh synthetic population (with configurable outbreak clusters) using the built-in generator
- **Upload CSV** — bring your own dataset (required columns: `age`, `gender`, `symptoms`, `lat`, `lng`, `date`, `state`)

## How Diagnosis Works

Each disease has a known symptom set (see `config.py`). For every patient:

```
score = |patient_symptoms ∩ disease_symptoms| / |disease_symptoms|  −  0.1 × |extra unrelated symptoms|
```

The disease with the highest score above a confidence threshold (default 0.6) is assigned. This is a simple, interpretable rule-based classifier — deliberately transparent rather than a black-box model, since the emphasis here is on the outbreak-detection pipeline built on top of it.

## How Cluster Detection Works

For each diagnosed disease, a pairwise **Haversine distance matrix** is computed between all cases, then fed into **DBSCAN** (`eps=radius_km`, `min_samples=min_cluster_size`, `metric='precomputed'`). This correctly handles real-world geography (unlike Euclidean distance on raw lat/lng, which distorts distances away from the equator) and requires no pre-specified number of clusters — outbreaks emerge naturally from spatial density.

## Tech Stack

- **Simulation**: Mesa (agent-based modeling framework)
- **Clustering**: scikit-learn (DBSCAN, precomputed Haversine distances)
- **Dashboard**: Streamlit, pydeck (2D geospatial map), Altair (charts)
- **Data**: pandas, NumPy

## Notes

- `generated_data.csv` and `uploaded_data.csv` are runtime artifacts written by the app when you generate or upload data — they're git-ignored, not part of the source dataset.
- Disease diagnosis logic is intentionally simple and rule-based for transparency; it is a demonstration/simulation tool and **not intended for real epidemiological or clinical use**.

## License

MIT — see [LICENSE](LICENSE).
