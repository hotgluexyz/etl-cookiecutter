# {{ cookiecutter.repo_name }}

Implement and extend this ETL using the [creating-hotglue-etl-scripts](https://github.com/hotgluexyz/hotglue-skills/blob/main/creating-hotglue-etl-scripts/SKILL.md) skill (source of truth).

{% if cookiecutter._script_kind | default('basic') == "transformation" %}
Stream mappings: `streams/<name>.py` or `read_streams/` / `write_streams/` with a `MAPPING` dict per file.
{% if cookiecutter._bidirectional | default('no') == "yes" %}
Bidirectional: `JOB_TYPE=read` → `read_streams/`; `JOB_TYPE=write` (default) → `write_streams/`.
{% endif %}
{% set mapping_style = cookiecutter._mapping_style | default(cookiecutter.mapping_style | default('fixed_mapping')) %}
{% if mapping_style.startswith("unified_schema_") %}
Unified schema: each **output** stream must be a **model class** from the pinned hotglue-models package in `requirements.txt`. Resolve `# TODO(agent): Confirm …` in stream files before shipping.
{% endif %}
{% endif %}