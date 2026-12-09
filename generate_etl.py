#!/usr/bin/env python3
"""Interactive ETL scaffold — asks only the questions that apply, then runs cookiecutter --no-input."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from _cookiecutter_resolve import ensure_supported_runtime  # noqa: E402

try:
    import click
except ImportError:
    print("Install click: pip install click", file=sys.stderr)
    sys.exit(1)

MAPPING_LABELS = {
    "fixed_mapping": "Fixed mapping — maps only in this repo",
    "widget_custom_mapping": "Hotglue widget custom mapping — repo defaults + UI tenant overrides",
    "unified_schema_accounting": "Unified accounting schema",
    "unified_schema_crm": "Unified CRM schema",
    "unified_schema_ecommerce": "Unified ecommerce schema",
}


def _flow_pair(
    heading: str,
    *,
    source_hint: str,
    target_hint: str,
    streams_hint: str,
    ask_streams: bool = True,
) -> tuple[str, str, str, str]:
    click.echo(f"\n--- {heading} ---")
    source_system = click.prompt(source_hint, default="")
    target_system = click.prompt(target_hint, default="")
    if not ask_streams:
        click.echo(
            "  Streams: from tenant-config (hooks/widget_scaffold_tenant_config.json "
            "or COOKIECUTTER_TENANT_CONFIG at generate time; runtime uses snapshots/tenant-config.json)."
        )
        return source_system, target_system, "", ""
    input_streams = click.prompt(streams_hint, default="")
    output_streams = click.prompt(
        "Output stream names (comma-separated; Enter = same as input)",
        default=input_streams,
    )
    return source_system, target_system, input_streams, output_streams


@click.command()
@click.option("--output-dir", type=click.Path(), default=".")
def main(output_dir: str) -> None:
    repo_name = click.prompt(
        "Project folder name (new directory for this repo)",
        default="my-etl-script",
    )
    click.echo("Script kind: basic = minimal etl.py | transformation = field mapping")
    script_kind = click.prompt(
        "Script kind",
        type=click.Choice(["basic", "transformation"]),
        default="basic",
    )
    if script_kind == "basic":
        click.echo("  → Simple script (minimal etl.py, no field mapping)")
    else:
        click.echo("  → Transform script (map fields between connectors)")

    if script_kind == "basic":
        template_dir = ROOT / "basic"
        ctx: dict[str, str] = {"repo_name": repo_name}
    else:
        click.echo("Data flow: one-way = single job | bidirectional = import + export jobs")
        flow = click.prompt(
            "Data flow",
            type=click.Choice(["one-way", "bidirectional"]),
            default="one-way",
        )
        if flow == "one-way":
            click.echo("  → One job direction (import or export only)")
        else:
            click.echo("  → Separate import and export jobs")
        ctx = {
            "repo_name": repo_name,
            "mapping_style": "fixed_mapping",
            "source_system": "",
            "target_system": "",
            "input_streams": "",
            "output_streams": "",
            "_bidirectional": "yes" if flow == "bidirectional" else "no",
        }
        for key, label in MAPPING_LABELS.items():
            click.echo(f"  {key}: {label}")
        mapping_style = click.prompt(
            "Field mappings (see keys above)",
            type=click.Choice(list(MAPPING_LABELS.keys())),
            default="fixed_mapping",
        )
        click.echo(f"  → {MAPPING_LABELS[mapping_style]}")
        ctx["mapping_style"] = mapping_style
        ctx["_mapping_style"] = mapping_style
        template_dir = ROOT / "transformation" / flow / mapping_style
        ask_streams = mapping_style != "widget_custom_mapping"
        if not ask_streams:
            click.echo(
                "  → Streams from tenant-config at runtime (snapshots/tenant-config.json)."
            )

        if flow == "bidirectional":
            s, t, i, o = _flow_pair(
                "Import (read) job",
                source_hint="Upstream system for import (sync input from)",
                target_hint="Downstream system for import (send transformed data to)",
                streams_hint="Import — stream names to read (comma-separated)",
                ask_streams=ask_streams,
            )
            ctx["source_system"], ctx["target_system"] = s, t
            ctx["input_streams"], ctx["output_streams"] = i, o
            ws, wt, wi, wo = _flow_pair(
                "Export (write) job",
                source_hint="Upstream system for export (sync input from)",
                target_hint="Downstream system for export (send data to)",
                streams_hint="Export — stream names to read (comma-separated)",
                ask_streams=ask_streams,
            )
            ctx["write_source_system"], ctx["write_target_system"] = ws, wt
            ctx["write_input_streams"], ctx["write_output_streams"] = wi, wo
        else:
            s, t, i, o = _flow_pair(
                "Single-direction job",
                source_hint="Upstream system (sync input from)",
                target_hint="Downstream system (send output to)",
                streams_hint="Stream names to read from sync input (comma-separated)",
                ask_streams=ask_streams,
            )
            ctx["source_system"], ctx["target_system"] = s, t
            ctx["input_streams"], ctx["output_streams"] = i, o

    exe, _ = ensure_supported_runtime()
    args = [exe, str(template_dir), "--no-input", "-o", output_dir]
    for key, value in ctx.items():
        args.append(f"{key}={value}")

    click.echo("Running: " + " ".join(args))
    env = os.environ.copy()
    env["ETL_COOKIECUTTER_TEMPLATE"] = str(template_dir.resolve())
    subprocess.run(args, check=True, env=env)


if __name__ == "__main__":
    main()