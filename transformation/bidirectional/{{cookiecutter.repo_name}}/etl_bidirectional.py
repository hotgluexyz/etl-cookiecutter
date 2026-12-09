{% set mapping_style = cookiecutter._mapping_style | default(cookiecutter.mapping_style | default('fixed_mapping')) %}
# READ {{ cookiecutter.source_system | default('') }} → {{ cookiecutter.target_system | default('') }}
# WRITE {{ cookiecutter.write_source_system | default('') }} → {{ cookiecutter.write_target_system | default('') }}
# {{ mapping_style }}

import os

import gluestick as gs

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
INPUT_DIR = f"{ROOT_DIR}/sync-output"
OUTPUT_DIR = f"{ROOT_DIR}/etl-output"

reader = gs.Reader(INPUT_DIR)

if os.environ.get("JOB_TYPE", "write") == "read":
    __COOKIECUTTER_READ_STREAM_CALLS__
else:
    __COOKIECUTTER_WRITE_STREAM_CALLS__