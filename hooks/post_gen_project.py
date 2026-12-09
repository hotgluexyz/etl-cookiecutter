"""Finalize generated ETL repo layout from script_kind, bidirectional, and mapping_style."""

from __future__ import annotations

import json
import os
import shutil
import sys
SCRIPT_KIND = "{{ cookiecutter.script_kind | default(cookiecutter._script_kind, true) }}"
BIDIRECTIONAL = "{{ cookiecutter._bidirectional | default(cookiecutter.bidirectional | default('no')) }}"
MAPPING_STYLE = "{{ cookiecutter._mapping_style | default(cookiecutter.mapping_style | default('fixed_mapping')) }}"
INPUT_STREAMS = "{{ cookiecutter.input_streams | default('') }}"
OUTPUT_STREAMS = "{{ cookiecutter.output_streams | default('') }}"
WRITE_IN = "{{ cookiecutter.write_input_streams | default('') }}"
WRITE_OUT = "{{ cookiecutter.write_output_streams | default('') }}"

UNIFIED_MODEL_MODULES = {
    "unified_schema_accounting": "hotglue_models_accounting.accounting",
    "unified_schema_crm": "hotglue_models_crm.crm",
    "unified_schema_ecommerce": "hotglue_models_ecommerce.ecommerce",
}


def _split_tables(raw: str) -> list[str]:
    return [t.strip() for t in raw.split(",") if t.strip()]


def _pair_streams(inputs: str, outputs: str) -> list[tuple[str, str]]:
    ins = _split_tables(inputs)
    outs = _split_tables(outputs)
    if not ins:
        return []
    if not outs:
        outs = ins[:]
    if len(outs) != len(ins):
        print(
            f"Warning: {len(ins)} input stream(s) but {len(outs)} output stream(s); "
            "padding or truncating outputs to match inputs (1st→1st, …).",
            file=sys.stderr,
        )
        if len(outs) < len(ins):
            outs = outs + ins[len(outs) :]
        else:
            outs = outs[: len(ins)]
    return list(zip(ins, outs))


def _load_scaffold_tenant_config() -> dict:
    candidates = [
        os.environ.get("COOKIECUTTER_TENANT_CONFIG"),
        os.path.join(
            os.environ.get("ETL_COOKIECUTTER_TEMPLATE", ""),
            "hooks",
            "widget_scaffold_tenant_config.json",
        ),
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            with open(path, encoding="utf-8") as handle:
                return json.load(handle)
    return {}


def _stream_map_from_tenant_config(tenant_config: dict, flow_id: str) -> dict[str, str]:
    raw = tenant_config.get("hotglue_mapping", {}).get("mapping", {})
    if not raw:
        return {}
    if raw.get("version") == "1.0":
        stream_map: dict[str, str] = {}
        for value in raw.values():
            if not isinstance(value, list):
                continue
            for entry in value:
                if isinstance(entry, dict) and "source" in entry and "target" in entry:
                    stream_map[str(entry["source"])] = str(entry["target"])
        return stream_map
    if flow_id and flow_id in raw and isinstance(raw[flow_id], dict):
        flow_mapping = raw[flow_id]
    elif len(raw) == 1:
        flow_mapping = next(iter(raw.values()))
    else:
        return {}
    if not isinstance(flow_mapping, dict):
        return {}
    stream_map = {}
    for combined_key in flow_mapping:
        if "/" not in combined_key:
            continue
        source_stream, target_stream = combined_key.split("/", 1)
        stream_map[source_stream] = target_stream
    return stream_map


def _oneway_widget_write_job() -> bool:
    return os.environ.get("COOKIECUTTER_JOB_TYPE", "read") == "write"


def _pairs_for_widget(
    inputs: str, outputs: str, *, write_job: bool
) -> list[tuple[str, str]]:
    manual = _pair_streams(inputs, outputs)
    if manual or MAPPING_STYLE != "widget_custom_mapping":
        return manual
    tenant_config = _load_scaffold_tenant_config()
    flow_id = os.environ.get("COOKIECUTTER_FLOW_ID", "exampleFlow")
    stream_map = _stream_map_from_tenant_config(tenant_config, flow_id)
    if not stream_map:
        return []
    if write_job:
        return [(out, inp) for inp, out in stream_map.items()]
    return list(stream_map.items())


def _remove(path: str) -> None:
    if os.path.isdir(path):
        shutil.rmtree(path)
    elif os.path.isfile(path):
        os.remove(path)


def _mapping_tests_src() -> str | None:
    template = os.environ.get("ETL_COOKIECUTTER_TEMPLATE")
    if template:
        stash = os.path.normpath(os.path.join(template, "hooks", "mapping_tests"))
        if os.path.isdir(stash):
            return stash
    cur = os.path.abspath(os.getcwd())
    for _ in range(8):
        stash = os.path.join(cur, "hooks", "mapping_tests")
        if os.path.isdir(stash):
            return stash
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return None


def _ensure_mapping_tests(project: str) -> None:
    """Transform repos: drop basic-only test_etl; fill tests from stash if cookiecutter omitted them."""
    tests_dir = os.path.join(project, "tests")
    test_etl = os.path.join(tests_dir, "test_etl.py")
    test_mappings = os.path.join(tests_dir, "test_mappings.py")
    _remove(test_etl)
    if os.path.isfile(test_mappings):
        return
    src = _mapping_tests_src()
    if not src:
        print(
            "Warning: tests/test_mappings.py missing; could not find hooks/mapping_tests "
            "(set ETL_COOKIECUTTER_TEMPLATE or run from the etl-cookiecutter checkout).",
            file=sys.stderr,
        )
        return
    os.makedirs(tests_dir, exist_ok=True)
    for name in os.listdir(src):
        if name == "test_etl.py":
            continue
        src_path = os.path.join(src, name)
        dest_path = os.path.join(tests_dir, name)
        if os.path.isdir(src_path):
            shutil.copytree(src_path, dest_path, dirs_exist_ok=True)
        else:
            shutil.copy2(src_path, dest_path)


def _write_stream_py(folder: str, stream: str, output_stream: str) -> None:
    widget = MAPPING_STYLE == "widget_custom_mapping"
    extra_utils = "transform_stream"
    export_stream_ref = "output_stream"
    validate_line = None
    unified_lines: list[str] = []

    if widget:
        extra_utils = "transform_stream, export_stream_for, field_mapping_key"
        export_stream_ref = ""

    if MAPPING_STYLE.startswith("unified_schema_"):
        model_module = UNIFIED_MODEL_MODULES[MAPPING_STYLE]
        model_class = output_stream
        unified_lines = [
            f"# TODO(agent): Confirm `{model_class}` is exported from `{model_module}`",
            "# (install the hotglue-models package from requirements.txt) before shipping.",
            f"from {model_module} import {model_class}",
        ]
        validate_line = f"    df = validate_unified_records(df, {model_class})"
        extra_utils = "transform_stream, validate_unified_records"
        export_stream_ref = f"{model_class}.__name__"

    lines = [
        f'"""Transform sync stream: {stream}"""',
        "",
        "import gluestick as gs",
    ]
    if widget:
        lines.append("import os")
    lines.extend(
        [
        "",
        f"from utils import {extra_utils}",
        "",
        *unified_lines,
        *([""] if unified_lines else []),
        f'INPUT_STREAM = "{stream}"',
        'MAPPING = dict(externalId="id")',
        ]
    )
    if not widget:
        lines.extend([f'output_stream = "{output_stream}"', "", ""])
    else:
        lines.extend(["", ""])
    lines.append(
        f"def map_{stream}(reader: gs.Reader, output_dir: str, overrides=None, mapping=None) -> None:"
    )
    lines.extend(
        [
            "    df = reader.get(INPUT_STREAM, catalog_types=True)",
            "    if df is None or df.empty:",
            "        return",
        ]
    )
    if widget:
        lines.extend(
            [
                '    mapping_key = field_mapping_key(INPUT_STREAM, os.environ.get("FLOW", ""))',
                "    effective = dict(MAPPING)",
                "    if overrides is not None:",
                "        tenant = overrides.get(mapping_key)",
                "        if tenant:",
                "            effective.update(tenant)",
                "    elif mapping:",
                "        effective.update(mapping)",
            ]
        )
    else:
        lines.extend(
            [
                "    effective = dict(MAPPING)",
                "    if mapping:",
                "        effective.update(mapping)",
            ]
        )
    lines.append("    df = transform_stream(df, effective)")
    if validate_line:
        lines.append(validate_line)
    if widget:
        lines.append(
            '    gs.to_export(df, export_stream_for(INPUT_STREAM, os.environ.get("FLOW", "")), output_dir, keys=["id"])'
        )
    else:
        lines.append(f"    gs.to_export(df, {export_stream_ref}, output_dir, keys=[\"id\"])")

    path = os.path.join(folder, f"{stream}.py")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def _stream_symbol(stream: str, *, write: bool, write_aliases: set[str]) -> str:
    if write and stream in write_aliases:
        return f"write_{stream}"
    return stream


def _stream_call(
    stream: str,
    widget: bool,
    *,
    write: bool,
    write_aliases: set[str],
    indent: str,
) -> str:
    sym = _stream_symbol(stream, write=write, write_aliases=write_aliases)
    override = ", overrides" if widget else ""
    return f"{indent}{sym}.map_{stream}(reader, OUTPUT_DIR{override})"


def _stream_calls_block(
    pairs: list[tuple[str, str]],
    widget: bool,
    *,
    write: bool,
    write_aliases: set[str],
    indent: str,
) -> str:
    if not pairs:
        return f"{indent}pass"
    return "\n".join(
        _stream_call(stream, widget, write=write, write_aliases=write_aliases, indent=indent)
        for stream, _ in pairs
    )


def _patch_etl(
    project: str,
    read_pairs: list[tuple[str, str]],
    write_pairs: list[tuple[str, str]],
    oneway_pairs: list[tuple[str, str]],
) -> None:
    etl_path = os.path.join(project, "etl.py")
    with open(etl_path, encoding="utf-8") as f:
        content = f.read()

    widget = MAPPING_STYLE == "widget_custom_mapping"
    import_lines: list[str] = []
    widget_runtime = False
    if BIDIRECTIONAL == "yes":
        read_names = [s for s, _ in read_pairs]
        write_names = [s for s, _ in write_pairs]
        write_aliases = set(read_names) & set(write_names)
        if read_names:
            import_lines.append(f"from read_streams import {', '.join(read_names)}")
        if write_names:
            write_import_parts: list[str] = []
            for stream in write_names:
                if stream in write_aliases:
                    write_import_parts.append(f"{stream} as write_{stream}")
                else:
                    write_import_parts.append(stream)
            import_lines.append(f"from write_streams import {', '.join(write_import_parts)}")
        widget_runtime = widget and not read_pairs and not write_pairs
        if widget_runtime:
            read_block = write_block = "    run_widget_streams(reader, OUTPUT_DIR, FLOW_ID)"
            import_lines.append("from utils import run_widget_streams")
        else:
            read_block = _stream_calls_block(
                read_pairs, widget, write=False, write_aliases=write_aliases, indent="    "
            )
            write_block = _stream_calls_block(
                write_pairs, widget, write=True, write_aliases=write_aliases, indent="    "
            )
        # Replace the full indented line so every call stays inside the if/else body.
        content = content.replace(
            "    __COOKIECUTTER_READ_STREAM_CALLS__",
            read_block,
        )
        content = content.replace(
            "    __COOKIECUTTER_WRITE_STREAM_CALLS__",
            write_block,
        )
    else:
        widget_runtime = widget and not oneway_pairs
        if widget_runtime:
            import_lines.append("from utils import run_widget_streams")
            stream_block = "run_widget_streams(reader, OUTPUT_DIR, FLOW_ID)"
        else:
            names = [s for s, _ in oneway_pairs]
            if names:
                import_lines.append(f"from streams import {', '.join(names)}")
            stream_block = _stream_calls_block(
                oneway_pairs, widget, write=False, write_aliases=set(), indent=""
            )
        content = content.replace("__COOKIECUTTER_STREAM_CALLS__", stream_block)

    if import_lines:
        anchor = "import gluestick as gs\n"
        content = content.replace(anchor, anchor + "\n".join(import_lines) + "\n", 1)

    with open(etl_path, "w", encoding="utf-8") as f:
        f.write(content)


def _finalize_etl(project: str) -> None:
    etl_py = os.path.join(project, "etl.py")
    if SCRIPT_KIND == "basic":
        shutil.move(os.path.join(project, "etl_basic.py"), etl_py)
        return
    if MAPPING_STYLE == "widget_custom_mapping":
        for name in ("etl_declarative.py", "etl_unified.py", "etl_bidirectional.py"):
            _remove(os.path.join(project, name))
        shutil.move(os.path.join(project, "etl_widget.py"), etl_py)
        return
    if BIDIRECTIONAL == "yes":
        shutil.move(os.path.join(project, "etl_bidirectional.py"), etl_py)
        return
    if MAPPING_STYLE.startswith("unified_schema_"):
        keep, drop = "etl_unified.py", "etl_declarative.py"
    else:
        keep, drop = "etl_declarative.py", "etl_unified.py"
    _remove(os.path.join(project, drop))
    shutil.move(os.path.join(project, keep), etl_py)


def main() -> None:
    project = os.getcwd()
    _finalize_etl(project)

    for stale in (
        "mapping.json",
        "mapping.schema.json",
        "docs",
        "reference_data",
        "stream_pairs.json",
        "stream_handlers.py",
    ):
        _remove(os.path.join(project, stale))

    if SCRIPT_KIND == "basic":
        for rel in (
            "utils.py",
            "read_streams",
            "write_streams",
            "streams",
            "tests/test_mappings.py",
            "tests/fixtures",
        ):
            _remove(os.path.join(project, rel))
        return

    _ensure_mapping_tests(project)

    if MAPPING_STYLE == "widget_custom_mapping":
        for rel in ("streams", "read_streams", "write_streams"):
            _remove(os.path.join(project, rel))
        return

    if BIDIRECTIONAL == "yes":
        _remove(os.path.join(project, "streams"))
        read_dir = os.path.join(project, "read_streams")
        write_dir = os.path.join(project, "write_streams")
        os.makedirs(read_dir, exist_ok=True)
        os.makedirs(write_dir, exist_ok=True)

        read_pairs = _pairs_for_widget(INPUT_STREAMS, OUTPUT_STREAMS, write_job=False)
        write_pairs = _pairs_for_widget(WRITE_IN, WRITE_OUT, write_job=True)
        for in_stream, out_stream in read_pairs:
            _write_stream_py(read_dir, in_stream, out_stream)
        for in_stream, out_stream in write_pairs:
            _write_stream_py(write_dir, in_stream, out_stream)
        _patch_etl(project, read_pairs, write_pairs, [])
    else:
        _remove(os.path.join(project, "read_streams"))
        _remove(os.path.join(project, "write_streams"))
        streams_dir = os.path.join(project, "streams")
        os.makedirs(streams_dir, exist_ok=True)
        oneway_pairs = _pairs_for_widget(
            INPUT_STREAMS, OUTPUT_STREAMS, write_job=_oneway_widget_write_job()
        )
        for in_stream, out_stream in oneway_pairs:
            _write_stream_py(streams_dir, in_stream, out_stream)
        _patch_etl(project, [], [], oneway_pairs)


if __name__ == "__main__":
    main()