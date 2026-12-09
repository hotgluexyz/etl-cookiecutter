
# READ quickbooks → snowflake
# WRITE snowflake → quickbooks
# fixed_mapping

import os

import gluestick as gs
from read_streams import customers
from write_streams import customers as write_customers

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
INPUT_DIR = f"{ROOT_DIR}/sync-output"
OUTPUT_DIR = f"{ROOT_DIR}/etl-output"

reader = gs.Reader(INPUT_DIR)

if os.environ.get("JOB_TYPE", "write") == "read":
    customers.map_customers(reader, OUTPUT_DIR)
else:
    write_customers.map_customers(reader, OUTPUT_DIR)