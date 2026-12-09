"""Transform sync stream: customers"""

import gluestick as gs

from utils import transform_stream, validate_unified_records

# TODO: Confirm `Account` is exported from `hotglue_models_accounting.accounting`
# (install the hotglue-models package from requirements.txt) before shipping.
from hotglue_models_accounting.accounting import Account

INPUT_STREAM = "customers"
MAPPING = dict(externalId="id")
output_stream = "Account"


def map_customers(reader: gs.Reader, output_dir: str, mapping=None) -> None:
    df = reader.get(INPUT_STREAM, catalog_types=True)
    if df is None or df.empty:
        return
    effective = dict(MAPPING)
    if mapping:
        effective.update(mapping)
    df = transform_stream(df, effective)
    df = validate_unified_records(df, Account)
    gs.to_export(df, Account.__name__, output_dir, keys=["Account"])
