"""Helpers for transformation ETL scripts."""

from __future__ import annotations

import os

import gluestick as gs
import pandas as pd

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
OUTPUT_DIR = os.path.join(ROOT_DIR, "etl-output")
EMPTY_MAP: dict = dict()


def transform_stream(df: pd.DataFrame, mapping: dict) -> pd.DataFrame:
    if not mapping:
        return df
    mapped = gs.map_fields_df(df, mapping, EMPTY_MAP)
    present = [c for c in mapping if c in mapped.columns]
    if present:
        mapped = mapped[present]
    return mapped