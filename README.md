# Garden[V]issima

An interactive data visualization app for the **Gardenissima** ski race results, built with Streamlit, Pandas, and Plotly.
The Gardenissima is an annual ski race held in Val Gardena, South Tyrol. This project is non-commercial and was built to make historical race data more accessible to participants and fans.

<img src="image/logo_gardenissima_badge.png" alt="Gardenissima logo" width="150"/>


The app is embedded on the [Gardenissima website](https://www.gardenissima.com) and provides a publicly accessible view of race results going back to 2010.

> **Note:** This is a public copy of the repository shared for reference. The full repository, including race data, is private to protect the personal data of participants (names, birth years, country). The code here is complete and functional, but the data files are not included.

---

## Features

**Rider Analysis**
- View the complete race history of any individual rider across all years they participated
- Compare up to 5 riders head-to-head, optionally filtered by category
- Toggle between raw values (time, rank, starting number) and normalized views (gap to leader, overall rank across categories, percentile in field)
- Year gaps are rendered as breaks in the chart rather than being skipped

**Yearly Analysis**
- Country distribution over time, tracks top 8 nations year by year, with remaining grouped as "Other"

**Multilingual**
- Full support for English, German, and Italian via GNU gettext

---

## Tech Stack

- [Streamlit](https://streamlit.io), app framework
- [Pandas](https://pandas.pydata.org), data processing
- [Plotly](https://plotly.com/python/), interactive charts

---

## Running Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app reads from `data/all_years.csv`. This file is not included here, the race data contains personal information (participant names, birth years, nationalities) and is not publicly distributed out of respect for participant privacy.

To run the app with your own data, provide a CSV file at `data/all_years.csv` with the following schema:

**CSV schema:**

| Column | Description |
|---|---|
| `year` | Race year |
| `category` | Race category (e.g. `MASTER A1 65-69 (NP)`) |
| `position` | Rank within category |
| `starting_number` | Bib number |
| `name` | Rider full name |
| `birth_year` | Birth year |
| `country` | ISO 2-letter country code |
| `time` | Race time as `M'SS.hh` |
| `time_seconds` | Race time in seconds |

---

## Translations

Translation strings live in `locales/`. To recompile `.mo` files after editing a `.po` file:

```bash
bash compile_translations.sh
```