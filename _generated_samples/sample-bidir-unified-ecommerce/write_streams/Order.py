"""Transform sync stream: Order"""

import gluestick as gs

from utils import transform_stream, validate_unified_records

# TODO: Confirm `orders` is exported from `hotglue_models_ecommerce.ecommerce`
# (install the hotglue-models package from requirements.txt) before shipping.
from hotglue_models_ecommerce.ecommerce import orders

INPUT_STREAM = "Order"
MAPPING = dict(externalId="id")
output_stream = "orders"


def map_Order(reader: gs.Reader, output_dir: str, mapping=None) -> None:
    df = reader.get(INPUT_STREAM, catalog_types=True)
    if df is None or df.empty:
        return
    effective = dict(MAPPING)
    if mapping:
        effective.update(mapping)
    df = transform_stream(df, effective)
    df = validate_unified_records(df, orders)
    gs.to_export(df, orders.__name__, output_dir, keys=["orders"])
