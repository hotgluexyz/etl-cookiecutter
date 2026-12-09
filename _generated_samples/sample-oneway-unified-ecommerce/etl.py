
# shopify → snowflake (unified_schema_ecommerce)

import os

import gluestick as gs
from streams import orders, products

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
INPUT_DIR = f"{ROOT_DIR}/sync-output"
OUTPUT_DIR = f"{ROOT_DIR}/etl-output"

reader = gs.Reader(INPUT_DIR)

orders.map_orders(reader, OUTPUT_DIR)
products.map_products(reader, OUTPUT_DIR)