"""Transform sync stream: invoices"""

import gluestick as gs

from utils import transform_stream, validate_unified_records

# TODO: Confirm `Invoice` is exported from `hotglue_models_accounting.accounting`
# (install the hotglue-models package from requirements.txt) before shipping.
from hotglue_models_accounting.accounting import Invoice

INPUT_STREAM = "invoices"
MAPPING = dict(externalId="id")
output_stream = "Invoice"


def map_invoices(reader: gs.Reader, output_dir: str, mapping=None) -> None:
    df = reader.get(INPUT_STREAM, catalog_types=True)
    if df is None or df.empty:
        return
    effective = dict(MAPPING)
    if mapping:
        effective.update(mapping)
    df = transform_stream(df, effective)
    df = validate_unified_records(df, Invoice)
    gs.to_export(df, Invoice.__name__, output_dir, keys=["Invoice"])
