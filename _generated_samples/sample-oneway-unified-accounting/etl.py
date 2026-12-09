
# quickbooks → snowflake (unified_schema_accounting)

import os

import gluestick as gs
from streams import customers, invoices

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
INPUT_DIR = f"{ROOT_DIR}/sync-output"
OUTPUT_DIR = f"{ROOT_DIR}/etl-output"

reader = gs.Reader(INPUT_DIR)

customers.map_customers(reader, OUTPUT_DIR)
invoices.map_invoices(reader, OUTPUT_DIR)