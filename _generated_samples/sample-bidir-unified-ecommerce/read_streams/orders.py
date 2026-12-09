"""Transform sync stream: orders"""

import gluestick as gs

from utils import transform_stream, validate_unified_records

# TODO: Confirm `Order` is exported from `hotglue_models_ecommerce.ecommerce`
# (install the hotglue-models package from requirements.txt) before shipping.
from hotglue_models_ecommerce.ecommerce import Order

INPUT_STREAM = "orders"
MAPPING = dict(externalId="id")
output_stream = "Order"


def map_orders(reader: gs.Reader, output_dir: str, mapping=None) -> None:
    df = reader.get(INPUT_STREAM, catalog_types=True)
    if df is None or df.empty:
        return
    effective = dict(MAPPING)
    if mapping:
        effective.update(mapping)
    df = transform_stream(df, effective)
    df = validate_unified_records(df, Order)
    gs.to_export(df, Order.__name__, output_dir, keys=["Order"])
