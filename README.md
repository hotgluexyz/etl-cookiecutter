# hotglue ETL Cookiecutter

Scaffold a new [hotglue](https://hotglue.com) ETL script repo: minimal starter or a layout with field mapping, streams, and tests.

Repository: https://github.com/hotgluexyz/etl-cookiecutter

**Requirements:** Python 3.10+ and Cookiecutter 2.3+.

## Install

```bash
pip install -U cookiecutter
```

## Use

Cookiecutter asks a few questions and creates a **new folder** in the current directory.

```bash
cookiecutter https://github.com/hotgluexyz/etl-cookiecutter.git
```

## Prompts and what they mean

### Project folder name (`repo_name`)

Name of the new directory that will hold your ETL repo (for example `acme-quickbooks-etl`).

### Script kind

| Choice | Meaning |
|--------|---------|
| **Simple (basic)** | One small `etl.py`. No mapping, reads input data and writes data to DEFAULT_EXPORT_FORMAT (env variable), singer by default. |
| **Transform (transformation)** | Starter for mapping connector data to another shape: `etl.py`, `utils.py`, one Python file per stream, and tests. |

### Data flow (transformation only)

| Choice | Meaning |
|--------|---------|
| **One-way** | One job direction—either import or export, not both in one template. |
| **Bidirectional** | Two directions: an **import** job and a separate **export** job, each with its own systems and streams. |

### Field mappings (`mapping_style`, transformation only)

| Choice | Meaning |
|--------|---------|
| **fixed_mapping** | Column maps live in this repo (defaults in each stream file). |
| **widget_custom_mapping** | Support for mappings tenants set in the hotglue UI, plus default fixed mappings like primery keys -> externalIds |
| **unified_schema_accounting** | Output rows follow hotglue’s unified **accounting** models (Pydantic). |
| **unified_schema_crm** | Unified **CRM** models. |
| **unified_schema_ecommerce** | Unified **ecommerce** models. |

### Systems and streams (transformation)

- **Upstream / source system** — Connector (or side) you **read** sync input from (example: `quickbooks`).
- **Downstream / target system** — Where transformed data is **for** (example: `snowflake`). Used in comments and docs; your flow config in hotglue still wires the real connectors.
- **Input streams** — Table/stream names in sync input, comma-separated (example: `customers,invoices`). **Not asked for `widget_custom_mapping`** — streams come from tenant config at runtime (`stream_name_mapping` / `fields_map` via `run_widget_streams()` in `utils.py`).
- **Output streams** — Names for files written to `etl-output`, comma-separated. If you leave them empty, they default to the same as input. For unified schema, each name must be a **Pydantic model class** from the matching hotglue-models package in `requirements.txt` (example: `Account,Invoice` for accounting). Generated stream files import that class and validate rows against it.

**Bidirectional** adds the same four fields again for the **export** job (`write_source_system`, `write_target_system`, `write_input_streams`, `write_output_streams`) — except **widget**, which only prompts for import/export **systems** (comments).

After generation, **fixed** and **unified** templates create one Python module per stream and wire them in `etl.py`. **Widget** templates ship a single `etl.py` that calls `run_widget_streams()` — no per-stream scaffold files.

## Job folders (local layout)

On a hotglue job (or when you run `etl.py` locally), files live under **`ROOT_DIR`** (defaults to the current directory). Generated scripts use these subfolders:

| Folder on disk | Role |
|----------------|------|
| **`sync-output/`** | **Sync input** — files from the upstream sync (tap or source connector). Your script reads from here. One file per stream (name before the iso datetime is the stream name, e.g. `customers-{iso datetime}.parquet` → stream `customers`). |
| **`etl-output/`** | **ETL output** — what your script writes after transforming data. Downstream steps (e.g. target connector) read from here. |
| **`snapshots/`** | **Snapshots** — optional state kept between runs (last-seen rows, tenant config, etc.). Basic scripts define this path; transformation scripts may use it for widget mappings (`tenant-config.json`) or your own `gluestick` snapshot helpers. |

### Reading input with gluestick

Script uses `gluestick.Reader` by default.`reader.get("stream_name")` where `stream_name` matches the file basename (without extension), looks in `sync-output/` and only picks up **`.csv`** and **`.parquet`** files. Other formats are ignored unless you read them yourself.

### Writing output with gluestick

`gluestick.to_export()` writes under `etl-output/`. Format is controlled by **`DEFAULT_EXPORT_FORMAT`** (default **`singer`**, the usual hotglue target format).

Supported values:

| `DEFAULT_EXPORT_FORMAT` | What you get |
|-------------------------|--------------|
| **`singer`** (default) | Singer records for the target connector |
| **`parquet`** | `.parquet` (zstd compression) |
| **`json`** | `.json` (array of records) |
| **`jsonl`** | `.jsonl` (one JSON object per line) |
| **`csv`** | `.csv` (any other value also falls back to CSV) |

Pass `export_format="parquet"` (or another value) on a single `to_export()` call to override the env var for that stream.

## After you generate

Create a virtual environment in your repo and install the requirements, it works with Hotglue transformation library 'Gluestick' by default.

```bash
cd your-repo-name
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Transformation repos include `tests/` stubs. Generated `AGENTS.md` links to the [creating-hotglue-etl-scripts](https://github.com/hotgluexyz/hotglue-skills/blob/main/creating-hotglue-etl-scripts/SKILL.md) skill — use that to implement mappings, not this README alone. Point hotglue at `etl.py` in your flow like any other custom ETL script.