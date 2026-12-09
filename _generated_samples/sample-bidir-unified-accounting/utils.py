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


def load_unified_model(stream_name: str):
    """Resolve a hotglue-models Pydantic class by etl-output stream name (class name in the models package)."""
    # TODO: Prefer explicit `from <models_module> import <Model>` in each stream file.
    # If you use this helper, verify stream_name exists on the unified schema module first.
    from hotglue_models_accounting import accounting as unified_schema
    return getattr(unified_schema, stream_name)


def validate_unified_records(df: pd.DataFrame, model) -> pd.DataFrame:
    """Validate rows against a hotglue-models Pydantic class."""
    validate_cfg = dict(timezone="UTC")
    records = gs.validate_model(
        df.to_dict(orient="records"), model, validate_cfg, raise_error=False
    )
    return pd.DataFrame([r.model_dump() for r in records]) if records else df