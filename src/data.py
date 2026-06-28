import re
import streamlit as st
import pandas as pd

from src.helpers import fmt_delta

# TODO: move this once we know where to store it
DATAFILE = "data/all_years.csv"

def normalise_category(cat: str) -> str:
    cat = cat.strip().upper()

    # Fix OCR-split PUNTEGGIATI variants (e.g. "PUNTE GGIATE", "PUNTEGGIA TE")
    cat = re.sub(r'PUNTE\s+GGIAT[EI]', 'PUNTEGGIATI', cat)
    cat = re.sub(r'PUNTEGGIA\s+T[EI]', 'PUNTEGGIATI', cat)
    cat = re.sub(r'PUNT\s+EGGIAT[EI]', 'PUNTEGGIATI', cat)
    # Normalise "NO PUNTEG" (typo/OCR) → "NON PUNTEG"
    cat = re.sub(r'\bNO\s+PUNTEG', 'NON PUNTEG', cat)

    # Detect scoring group BEFORE stripping:
    # Remove all "NON PUNTEG..." occurrences, then check if PUNTEG still remains
    # — that means there's a standalone scored group alongside the non-scored one.
    cat_no_np = re.sub(r'NON\s+PUNTEG\w*', '', cat)
    has_p  = bool(re.search(r'PUNTEG', cat_no_np))
    has_np = bool(re.search(r'NON\s+PUNTEG', cat))

    if has_p and has_np:
        suffix = ' (P+NP)'
    elif has_p:
        suffix = ' (P)'
    elif has_np:
        suffix = ' (NP)'
    else:
        suffix = ''

    # Unify Deaflympics naming variants
    cat = re.sub(r'DEAFLYMPICS\s+(WOMEN|FEMMINILE).*', 'DEAFLYMPICS FEMMINILE', cat)
    cat = re.sub(r'DEAFLYMPICS\s+(MEN|MASCHILE).*',    'DEAFLYMPICS MASCHILE',  cat)

    # Strip gender suffix from Giornalisti/e
    cat = re.sub(r'(GIORNALIST[IE]).*$', r'\1', cat)

    # Normalize spaces around + (OCR adds spaces: "A3 + A2 + A1" → "A3+A2+A1")
    cat = re.sub(r'\s*\+\s*', '+', cat)

    # Strip year-range segments (e.g. "1977-81", "82-91", "1996-2000")
    cat = re.sub(r'\s+\d{2,4}-\d{2,4}', '', cat)

    # Strip PUNTEGGIATI / NON PUNTEGGIATI and everything that follows
    cat = re.sub(r'\s+(NON\s+)?PUNTEG.*$', '', cat)

    # Strip any leftover trailing " E" connector
    cat = re.sub(r'\s+E\s*$', '', cat)

    cat = re.sub(r'\s+', ' ', cat).strip()
    return cat + suffix


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATAFILE)
    df["category_norm"] = df["category"].apply(normalise_category)
    df["year"] = df["year"].astype(int)
    df["position"] = pd.to_numeric(df["position"], errors="coerce")
    df["time_seconds"] = pd.to_numeric(df["time_seconds"], errors="coerce")

    df["overall_rank"] = (
        df.groupby("year")["time_seconds"]
        .rank(method="min", ascending=True, na_option="keep")
        .astype("Int64")
    )

    return df


@st.cache_data
def get_norm_stats() -> pd.DataFrame:
  df = load_data()
  return df.groupby("year").agg(
            min_time=("time_seconds", "min"),
            max_starting=("starting_number", "max"),).reset_index()


@st.cache_data
def get_dataset_years() -> list:
  return sorted(load_data()["year"].unique())


def add_norm_columns(sub: pd.DataFrame) -> pd.DataFrame:
    """Merge normalisation stats and compute delta/percentile columns."""
    norm_stats = get_norm_stats()
    sub = sub.merge(norm_stats, on="year", how="left")
    sub["time_delta"] = sub["time_seconds"] - sub["min_time"]
    sub["time_delta_fmt"] = sub["time_delta"].apply(fmt_delta)
    sub["starting_pct"] = sub["starting_number"] / sub["max_starting"] * 100
    sub["starting_pct_fmt"] = sub["starting_pct"].apply(
        lambda x: f"{x:.1f}%" if pd.notna(x) else ""
    )
    return sub


def fill_year_gaps(rd: pd.DataFrame) -> pd.DataFrame:
    """Expand to every dataset year within the rider's active range.
    Years where the rider didn't race become NaN rows, which breaks
    Plotly's connecting line instead of jumping over the gap."""
    dataset_years = get_dataset_years()
    lo, hi = rd["year"].min(), rd["year"].max()
    active = pd.DataFrame({"year": [y for y in dataset_years if lo <= y <= hi]})
    return active.merge(rd, on="year", how="left")