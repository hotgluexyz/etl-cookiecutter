"""Transform sync stream: Account"""

import gluestick as gs

from utils import transform_stream, validate_unified_records

# TODO: Confirm `customers` is exported from `hotglue_models_accounting.accounting`
# (install the hotglue-models package from requirements.txt) before shipping.
from hotglue_models_accounting.accounting import customers

INPUT_STREAM = "Account"
MAPPING = dict(externalId="id")
output_stream = "customers"


def map_Account(reader: gs.Reader, output_dir: str, mapping=None) -> None:
    df = reader.get(INPUT_STREAM, catalog_types=True)
    if df is None or df.empty:
        return
    effective = dict(MAPPING)
    if mapping:
        effective.update(mapping)
    df = transform_stream(df, effective)
    df = validate_unified_records(df, customers)
    gs.to_export(df, customers.__name__, output_dir, keys=["customers"])
