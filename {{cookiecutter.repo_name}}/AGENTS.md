# {{ cookiecutter.repo_name }}

Agent instructions: **hotglue-skills** → `creating-hotglue-etl-scripts`.

{% if cookiecutter._script_kind | default('basic') == "transformation" %}
Stream mappings: `streams/<name>.py` or `read_streams/` / `write_streams/` with a `mapping` dict per file.
{% if cookiecutter.mapping_style is defined and cookiecutter.mapping_style.startswith("unified_schema_") %}
Unified schema: each stream’s **output** name must be a **model class** from the pinned hotglue-models package in `requirements.txt`. Generated stream files import that class directly; resolve every `# TODO(agent): Confirm ... exists` before shipping.
{% endif %}
{% endif %}