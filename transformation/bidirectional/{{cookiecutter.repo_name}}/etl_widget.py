# READ {{ cookiecutter.source_system | default('') }} → {{ cookiecutter.target_system | default('') }}
# WRITE {{ cookiecutter.write_source_system | default('') }} → {{ cookiecutter.write_target_system | default('') }}
# widget_custom_mapping

import os

import gluestick as gs

from utils import run_widget_streams

ROOT_DIR = os.environ.get("ROOT_DIR", ".")
INPUT_DIR = f"{ROOT_DIR}/sync-output"
OUTPUT_DIR = f"{ROOT_DIR}/etl-output"
FLOW_ID = os.environ.get("FLOW", "")

reader = gs.Reader(INPUT_DIR)
run_widget_streams(reader, OUTPUT_DIR, FLOW_ID)