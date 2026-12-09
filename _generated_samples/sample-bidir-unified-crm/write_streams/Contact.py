"""Transform sync stream: Contact"""

import gluestick as gs

from utils import transform_stream, validate_unified_records

# TODO: Confirm `contacts` is exported from `hotglue_models_crm.crm`
# (install the hotglue-models package from requirements.txt) before shipping.
from hotglue_models_crm.crm import contacts

INPUT_STREAM = "Contact"
MAPPING = dict(externalId="id")
output_stream = "contacts"


def map_Contact(reader: gs.Reader, output_dir: str, mapping=None) -> None:
    df = reader.get(INPUT_STREAM, catalog_types=True)
    if df is None or df.empty:
        return
    effective = dict(MAPPING)
    if mapping:
        effective.update(mapping)
    df = transform_stream(df, effective)
    df = validate_unified_records(df, contacts)
    gs.to_export(df, contacts.__name__, output_dir, keys=["contacts"])
