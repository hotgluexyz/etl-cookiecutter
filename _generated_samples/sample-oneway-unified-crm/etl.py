
# hubspot → snowflake (unified_schema_crm)

import os

import gluestick as gs
from streams import contacts, deals

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
INPUT_DIR = f"{ROOT_DIR}/sync-output"
OUTPUT_DIR = f"{ROOT_DIR}/etl-output"

reader = gs.Reader(INPUT_DIR)

contacts.map_contacts(reader, OUTPUT_DIR)
deals.map_deals(reader, OUTPUT_DIR)