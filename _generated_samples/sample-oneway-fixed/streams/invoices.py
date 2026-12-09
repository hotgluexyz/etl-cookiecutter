"""Transform sync stream: invoices"""

import gluestick as gs

from utils import transform_stream

INPUT_STREAM = "invoices"
MAPPING = dict(externalId="id")
output_stream = "invoices"


def map_invoices(reader: gs.Reader, output_dir: str, mapping=None) -> None:
    df = reader.get(INPUT_STREAM, catalog_types=True)
    if df is None or df.empty:
        return
    effective = dict(MAPPING)
    if mapping:
        effective.update(mapping)
    df = transform_stream(df, effective)
    gs.to_export(df, output_stream, output_dir, keys=["externalId"])
