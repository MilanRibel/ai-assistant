#!/usr/bin/env bash
# Runs the hook command from hooks.json the way VS Code would (bash), in three situations.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)/plugins/ds-workflow"
CMD="$(python3 -c "import json,sys; print(json.load(open('$ROOT/hooks.json'))['hooks']['preToolUse'][0]['bash'])")"
REPO="$(mktemp -d)"; touch "$REPO/ds-workflow.toml"
REQ="{\"tool_name\":\"read_file\",\"tool_input\":{\"filePath\":\"data/x.csv\"},\"cwd\":\"$REPO\"}"
check(){ out="$(echo "$REQ" | env $2 bash -c "$CMD")"; echo "$out" | grep -q "$3" && echo "ok   $1" || { echo "FAIL $1: $out"; exit 1; }; }
check "PLUGIN_ROOT set -> guard runs"           "PLUGIN_ROOT=$ROOT"              "is a data file"
check "only CLAUDE_PLUGIN_ROOT set -> runs"     "-u PLUGIN_ROOT CLAUDE_PLUGIN_ROOT=$ROOT" "is a data file"
check "no root -> readable denial"              "-u PLUGIN_ROOT"                 "cannot find the plugin folder"
