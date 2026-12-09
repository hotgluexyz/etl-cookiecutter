
# READ quickbooks → snowflake
# WRITE snowflake → quickbooks
# unified_schema_accounting

import os

import gluestick as gs
from read_streams import customers
from write_streams import Account

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
INPUT_DIR = f"{ROOT_DIR}/sync-output"
OUTPUT_DIR = f"{ROOT_DIR}/etl-output"

reader = gs.Reader(INPUT_DIR)

if os.environ.get("JOB_TYPE", "write") == "read":
    customers.map_customers(reader, OUTPUT_DIR)
else:
    Account.map_Account(reader, OUTPUT_DIR)