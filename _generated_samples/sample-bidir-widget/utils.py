"""Helpers for transformation ETL scripts."""

from __future__ import annotations

import os

import gluestick as gs
import pandas as pd

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
OUTPUT_DIR = os.path.join(ROOT_DIR, "etl-output")
EMPTY_MAP: dict = dict()

import json
from typing import Dict

DEFAULT_FIELD_MAP: dict = dict(externalId="id")


def load_tenant_config() -> dict:
    path = os.path.join(ROOT_DIR, "snapshots", "tenant-config.json")
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return dict()


def tenant_custom_mapping(flow_id: str) -> tuple[Dict[str, dict], Dict[str, str]]:
    tenant_config = load_tenant_config()
    if not tenant_config:
        return dict(), dict()
    fields_map, stream_name_mapping = gs.read_tenant_custom_mapping(
        tenant_config, flow_id=flow_id
    )
    clean_fields = {
        stream: mapping
        for stream, mapping in fields_map.items()
        if isinstance(mapping, dict)
    }
    return clean_fields, dict(stream_name_mapping)


def tenant_mapping_overrides(flow_id: str) -> Dict[str, dict]:
    fields_map, _ = tenant_custom_mapping(flow_id)
    return fields_map


def is_write_job() -> bool:
    return os.environ.get("JOB_TYPE", "write") == "write"


def field_mapping_key(sync_stream: str, flow_id: str) -> str:
    """Key into tenant field maps for a sync-output stream basename."""
    _, stream_name_mapping = tenant_custom_mapping(flow_id)
    if not stream_name_mapping:
        return sync_stream
    if is_write_job():
        output_to_input = {out: inp for inp, out in stream_name_mapping.items()}
        return output_to_input.get(sync_stream, sync_stream)
    return sync_stream


def export_stream_for(sync_stream: str, flow_id: str) -> str:
    """etl-output stream name for a sync-output basename."""
    _, stream_name_mapping = tenant_custom_mapping(flow_id)
    if not stream_name_mapping:
        return sync_stream
    if is_write_job():
        output_to_input = {out: inp for inp, out in stream_name_mapping.items()}
        return output_to_input.get(sync_stream, sync_stream)
    return stream_name_mapping.get(sync_stream, sync_stream)


def widget_sync_export_pairs(flow_id: str) -> list[tuple[str, str]]:
    """(sync-output stream, etl-output stream) from tenant widget mapping."""
    _, stream_name_mapping = tenant_custom_mapping(flow_id)
    if not stream_name_mapping:
        return []
    if is_write_job():
        return [(out, inp) for inp, out in stream_name_mapping.items()]
    return list(stream_name_mapping.items())


def run_widget_streams(reader: gs.Reader, output_dir: str, flow_id: str) -> None:
    """Transform every stream pair from tenant-config (when no per-stream modules)."""
    fields_map, _ = tenant_custom_mapping(flow_id)
    for sync_stream, _export_stream in widget_sync_export_pairs(flow_id):
        df = reader.get(sync_stream, catalog_types=True)
        if df is None or df.empty:
            continue
        effective = dict(DEFAULT_FIELD_MAP)
        key = field_mapping_key(sync_stream, flow_id)
        tenant_fields = fields_map.get(key)
        if tenant_fields:
            effective.update(tenant_fields)
        df = transform_stream(df, effective)
        out_name = export_stream_for(sync_stream, flow_id)
        gs.to_export(df, out_name, output_dir, keys=["externalId"])


def transform_stream(df: pd.DataFrame, mapping: dict) -> pd.DataFrame:
    if not mapping:
        return df
    mapped = gs.map_fields_df(df, mapping, EMPTY_MAP)
    present = [c for c in mapping if c in mapped.columns]
    if present:
        mapped = mapped[present]
    return mapped