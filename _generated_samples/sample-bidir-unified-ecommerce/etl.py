
# READ shopify → snowflake
# WRITE snowflake → shopify
# unified_schema_ecommerce

import os

import gluestick as gs
from read_streams import orders
from write_streams import Order

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
INPUT_DIR = f"{ROOT_DIR}/sync-output"
OUTPUT_DIR = f"{ROOT_DIR}/etl-output"

reader = gs.Reader(INPUT_DIR)

if os.environ.get("JOB_TYPE", "write") == "read":
    orders.map_orders(reader, OUTPUT_DIR)
else:
    Order.map_Order(reader, OUTPUT_DIR)