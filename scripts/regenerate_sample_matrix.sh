#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT_DIR="${1:-$ROOT/_generated_samples}"
TC="$ROOT/hooks/widget_scaffold_tenant_config.json"

rm -rf "$OUT_DIR"
mkdir -p "$OUT_DIR"

cc() { cookiecutter "$1" --no-input -o "$OUT_DIR" "${@:2}"; }

cc "$ROOT/basic" repo_name=sample-basic

cc "$ROOT/transformation/one-way/fixed_mapping" \
  repo_name=sample-oneway-fixed source_system=quickbooks target_system=snowflake \
  input_streams=customers,invoices output_streams=customers,invoices

cc "$ROOT/transformation/one-way/widget_custom_mapping" \
  repo_name=sample-oneway-widget source_system=quickbooks target_system=snowflake

cc "$ROOT/transformation/one-way/unified_schema_accounting" \
  repo_name=sample-oneway-unified-accounting source_system=quickbooks target_system=snowflake \
  input_streams=customers,invoices output_streams=Account,Invoice

cc "$ROOT/transformation/one-way/unified_schema_crm" \
  repo_name=sample-oneway-unified-crm source_system=hubspot target_system=snowflake \
  input_streams=contacts,deals output_streams=Contact,Deal

cc "$ROOT/transformation/one-way/unified_schema_ecommerce" \
  repo_name=sample-oneway-unified-ecommerce source_system=shopify target_system=snowflake \
  input_streams=orders,products output_streams=Order,Product

cc "$ROOT/transformation/bidirectional/fixed_mapping" \
  repo_name=sample-bidir-fixed source_system=quickbooks target_system=snowflake \
  input_streams=customers output_streams=customers \
  write_source_system=snowflake write_target_system=quickbooks \
  write_input_streams=customers write_output_streams=customers

cc "$ROOT/transformation/bidirectional/widget_custom_mapping" \
  repo_name=sample-bidir-widget source_system=quickbooks target_system=snowflake \
  write_source_system=snowflake write_target_system=quickbooks

cc "$ROOT/transformation/bidirectional/unified_schema_accounting" \
  repo_name=sample-bidir-unified-accounting source_system=quickbooks target_system=snowflake \
  input_streams=customers output_streams=Account \
  write_source_system=snowflake write_target_system=quickbooks \
  write_input_streams=Account write_output_streams=customers

cc "$ROOT/transformation/bidirectional/unified_schema_crm" \
  repo_name=sample-bidir-unified-crm source_system=hubspot target_system=snowflake \
  input_streams=contacts output_streams=Contact \
  write_source_system=snowflake write_target_system=hubspot \
  write_input_streams=Contact write_output_streams=contacts

cc "$ROOT/transformation/bidirectional/unified_schema_ecommerce" \
  repo_name=sample-bidir-unified-ecommerce source_system=shopify target_system=snowflake \
  input_streams=orders output_streams=Order \
  write_source_system=snowflake write_target_system=shopify \
  write_input_streams=Order write_output_streams=orders

for w in sample-oneway-widget sample-bidir-widget; do
  mkdir -p "$OUT_DIR/$w/snapshots"
  cp "$TC" "$OUT_DIR/$w/snapshots/tenant-config.json"
done

python3 -m compileall -q "$OUT_DIR"
find "$OUT_DIR" -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
python3 "$ROOT/scripts/validate_generated_samples.py"
echo "Generated 11 samples in $OUT_DIR"