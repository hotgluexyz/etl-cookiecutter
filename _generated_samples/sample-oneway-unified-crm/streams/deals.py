"""Transform sync stream: deals"""

import gluestick as gs

from utils import transform_stream, validate_unified_records

# TODO: Confirm `Deal` is exported from `hotglue_models_crm.crm`
# (install the hotglue-models package from requirements.txt) before shipping.
from hotglue_models_crm.crm import Deal

INPUT_STREAM = "deals"
MAPPING = dict(externalId="id")
output_stream = "Deal"


def map_deals(reader: gs.Reader, output_dir: str, mapping=None) -> None:
    df = reader.get(INPUT_STREAM, catalog_types=True)
    if df is None or df.empty:
        return
    effective = dict(MAPPING)
    if mapping:
        effective.update(mapping)
    df = transform_stream(df, effective)
    df = validate_unified_records(df, Deal)
    gs.to_export(df, Deal.__name__, output_dir, keys=["Deal"])
