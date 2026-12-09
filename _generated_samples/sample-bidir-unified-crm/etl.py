
# READ hubspot → snowflake
# WRITE snowflake → hubspot
# unified_schema_crm

import os

import gluestick as gs
from read_streams import contacts
from write_streams import Contact

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
INPUT_DIR = f"{ROOT_DIR}/sync-output"
OUTPUT_DIR = f"{ROOT_DIR}/etl-output"

reader = gs.Reader(INPUT_DIR)

if os.environ.get("JOB_TYPE", "write") == "read":
    contacts.map_contacts(reader, OUTPUT_DIR)
else:
    Contact.map_Contact(reader, OUTPUT_DIR)