"""Transform sync stream: products"""

import gluestick as gs

from utils import transform_stream, validate_unified_records

# TODO: Confirm `Product` is exported from `hotglue_models_ecommerce.ecommerce`
# (install the hotglue-models package from requirements.txt) before shipping.
from hotglue_models_ecommerce.ecommerce import Product

INPUT_STREAM = "products"
MAPPING = dict(externalId="id")
output_stream = "Product"


def map_products(reader: gs.Reader, output_dir: str, mapping=None) -> None:
    df = reader.get(INPUT_STREAM, catalog_types=True)
    if df is None or df.empty:
        return
    effective = dict(MAPPING)
    if mapping:
        effective.update(mapping)
    df = transform_stream(df, effective)
    df = validate_unified_records(df, Product)
    gs.to_export(df, Product.__name__, output_dir, keys=["Product"])
