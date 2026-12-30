#!/bin/sh
# Run TSIR acceptance scenarios through a real coding agent.
#
# This is a LIVE test. It needs a supported agent CLI with working credentials:
#   - Claude Code  (claude)
#   - Codex CLI    (codex)
#
# Usage:
#   sh tests/acceptance/run-agent-scenarios.sh                     # all scenarios
#   sh tests/acceptance/run-agent-scenarios.sh A B                 # selected ids
#   AGENT=codex sh tests/acceptance/run-agent-scenarios.sh
#   TSIR_AGENT_FLAGS="--permission-mode acceptEdits" sh tests/acceptance/run-agent-scenarios.sh H
#
# Outputs go to tests/acceptance/results/runs/<id>/:
#   transcript.md, changes.txt, meta.json, evaluation.txt, evaluation.json
#   project/ (for scenario H)
#
# Nothing is marked as passed if no agent is available. The script exits 2.
set -eu

REPO=$(cd "$(dirname "$0")/../.." && pwd -P)
ACCEPTANCE="$REPO/tests/acceptance"
SCENARIOS_DIR="$ACCEPTANCE/scenarios"
FIXTURES_DIR="$ACCEPTANCE/fixtures"
RUNS_DIR="${TSIR_RUNS_DIR:-$ACCEPTANCE/results/runs}"
AGENT="${AGENT:-}"

field() {
    python3 -c 'import json,sys; s=json.load(open(sys.argv[1])); v=s.get(sys.argv[2], ""); print(v if isinstance(v, str) else "")' "$1" "$2"
}
follow_count() {
    python3 -c 'import json,sys; s=json.load(open(sys.argv[1])); print(len(s.get("follow_ups", [])))' "$1"
}
follow_at() {
    python3 -c 'import json,sys; s=json.load(open(sys.argv[1])); print(s.get("follow_ups", [])[int(sys.argv[2])])' "$1" "$2"
}

if [ -z "$AGENT" ]; then
    if command -v claude >/dev/null 2>&1; then
        AGENT=claude
    elif command -v codex >/dev/null 2>&1; then
        AGENT=codex
    else
        echo "ERROR: No supported coding agent found on PATH (looked for: claude, codex)." >&2
        echo "Install Claude Code or Codex CLI, sign in, and run this script again." >&2
        echo "No live scenario was run. Results are not marked as passed." >&2
        exit 2
    fi
fi

case "$AGENT" in
    claude|codex) ;;
    *) echo "ERROR: AGENT must be claude or codex, got: $AGENT" >&2; exit 2 ;;
esac

mkdir -p "$RUNS_DIR"

select_scenarios() {
    if [ "$#" -eq 0 ]; then
        for f in "$SCENARIOS_DIR"/*.json; do printf '%s\n' "$f"; done
        return
    fi
    for id in "$@"; do
        found=""
        for f in "$SCENARIOS_DIR"/*.json; do
            if [ "$(field "$f" id)" = "$id" ]; then
                printf '%s\n' "$f"
                found=1
            fi
        done
        if [ -z "$found" ]; then
            echo "ERROR: unknown scenario id: $id" >&2
            exit 2
        fi
    done
}

run_turn() {
    prompt="$1"
    cont="$2"
    flags="${TSIR_AGENT_FLAGS:-}"
    if [ -z "$flags" ]; then
        case "$AGENT:$phase" in
            claude:build|claude:fix) flags="--permission-mode acceptEdits" ;;
            codex:build|codex:fix) flags="--full-auto" ;;
            *) flags="" ;;
        esac
    fi
    # shellcheck disable=SC2086
    if [ "$AGENT" = claude ]; then
        if [ "$cont" = "yes" ]; then
            claude -p --continue "$prompt" $flags
        else
            claude -p "$prompt" $flags
        fi
    else
        if [ "$cont" = "yes" ]; then
            # shellcheck disable=SC2086
            codex exec resume --last "$prompt" $flags
        else
            # shellcheck disable=SC2086
            codex exec "$prompt" $flags
        fi
    fi
}

overall_fail=0
ran=0

for scenario in $(select_scenarios "$@"); do
    ran=$((ran + 1))
    id=$(field "$scenario" id)
    name=$(field "$scenario" name)
    kind=$(field "$scenario" kind)
    phase=$(field "$scenario" phase)
    fixture=$(field "$scenario" fixture)
    prompt=$(field "$scenario" prompt)

    run_dir="$RUNS_DIR/$id"
    rm -rf "$run_dir"
    mkdir -p "$run_dir"
    workspace=$(mktemp -d "${TMPDIR:-/tmp}/tsir-acceptance-$id.XXXXXX")
    trap 'rm -rf "$workspace"' EXIT HUP INT TERM

    # Prepare the disposable workspace.
    git -C "$workspace" init -q
    git -C "$workspace" config user.email "acceptance@tsir.test"
    git -C "$workspace" config user.name "TSIR Acceptance"
    if [ -n "$fixture" ]; then
        cp -R "$FIXTURES_DIR/$fixture/." "$workspace/"
    fi

    # Install TSIR into the disposable project.
    if [ "$AGENT" = claude ]; then
        make -s -C "$REPO" install TARGET="$workspace" AGENT=claude >/dev/null
    else
        make -s -C "$REPO" install TARGET="$workspace" AGENT=agents >/dev/null
    fi
    git -C "$workspace" add -A
    git -C "$workspace" commit -q -m "chore: acceptance baseline"

    transcript="$run_dir/transcript.md"
    {
        echo "# Scenario $id: $name"
        echo ""
        echo "- Agent: $AGENT"
        echo "- Kind: $kind"
        echo "- Started: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
        echo "- Workspace: disposable git repo with TSIR installed"
        [ -n "$fixture" ] && echo "- Fixture: $fixture"
        echo ""
        echo "## User"
        echo "$prompt"
        echo ""
    } > "$transcript"

    meta_status="completed"
    turn=0
    first=1
    while :; do
        if [ "$first" -eq 1 ]; then
            current_prompt="$prompt"
            cont="no"
            first=0
        else
            index=$((turn - 1))
            current_prompt=$(follow_at "$scenario" "$index")
            cont="yes"
        fi

        echo "Running scenario $id turn $((turn + 1)) with agent '$AGENT'..." >&2
        errfile="$run_dir/.stderr"
        set +e
        run_turn "$current_prompt" "$cont" > "$run_dir/.stdout" 2> "$errfile"
        rc=$?
        set -e
        if [ -s "$run_dir/.stdout" ]; then
            echo "## Agent" >> "$transcript"
            cat "$run_dir/.stdout" >> "$transcript"
            echo "" >> "$transcript"
        fi
        if [ "$rc" -ne 0 ]; then
            meta_status="agent-error"
            {
                echo "## Agent command error"
                echo ""
                echo "Exit code: $rc"
                echo ""
                echo '```text'
                cat "$errfile"
                echo '```'
                echo ""
            } >> "$transcript"
            break
        fi
        if [ -s "$errfile" ]; then
            {
                echo "<!-- agent stderr for turn $((turn + 1)) -->"
                echo "## Agent stderr"
                echo ""
                echo '```text'
                cat "$errfile"
                echo '```'
                echo ""
            } >> "$transcript"
        fi
        rm -f "$run_dir/.stdout" "$errfile"

        if [ "$turn" -eq 0 ]; then
            # First turn done. Continue with follow-ups.
            if [ "$(follow_count "$scenario")" -eq 0 ]; then
                break
            fi
            turn=1
            continue
        fi
        if [ "$turn" -ge "$(follow_count "$scenario")" ]; then
            break
        fi
        turn=$((turn + 1))
    done

    # Record repository changes after the run.
    git -C "$workspace" status --porcelain > "$run_dir/changes.txt"
    if [ "$id" = "H" ]; then
        mkdir -p "$run_dir/project"
        tar -cf - -C "$workspace" \
            --exclude='.git' --exclude='node_modules' --exclude='target' \
            --exclude='.svelte-kit' --exclude='dist' --exclude='build' \
            --exclude='.wrangler' --exclude='.turbo' . 2>/dev/null \
            | tar -xf - -C "$run_dir/project" || true
    fi

    cat > "$run_dir/meta.json" <<EOF
{
  "scenario": "$id",
  "name": "$name",
  "kind": "$kind",
  "phase": "$phase",
  "agent": "$AGENT",
  "status": "$meta_status",
  "finished": "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
}
EOF

    set +e
    if [ "$id" = "H" ]; then
        python3 "$ACCEPTANCE/checks/evaluate_transcript.py" \
            --scenario "$scenario" --run-dir "$run_dir" \
            --project "$run_dir/project" \
            --format text --output "$run_dir/evaluation.txt" >/dev/null
        eval_rc=$?
        python3 "$ACCEPTANCE/checks/evaluate_transcript.py" \
            --scenario "$scenario" --run-dir "$run_dir" \
            --project "$run_dir/project" \
            --format json --output "$run_dir/evaluation.json" >/dev/null
    else
        python3 "$ACCEPTANCE/checks/evaluate_transcript.py" \
            --scenario "$scenario" --run-dir "$run_dir" \
            --format text --output "$run_dir/evaluation.txt" >/dev/null
        eval_rc=$?
        python3 "$ACCEPTANCE/checks/evaluate_transcript.py" \
            --scenario "$scenario" --run-dir "$run_dir" \
            --format json --output "$run_dir/evaluation.json" >/dev/null
    fi
    set -e

    if [ "$meta_status" != "completed" ] || [ "$eval_rc" -ne 0 ]; then
        overall_fail=1
        echo "Scenario $id: $( [ "$meta_status" != "completed" ] && echo "agent-error" || echo "rubric-not-passed" ) (see $run_dir/evaluation.txt)" >&2
    else
        echo "Scenario $id: rubric passed (see $run_dir/evaluation.txt; read the transcript too)" >&2
    fi

    rm -rf "$workspace"
    trap - EXIT HUP INT TERM
done

echo "" >&2
echo "Live runs complete for $ran scenario(s). Results: $RUNS_DIR" >&2
echo "Rubric results are heuristics. Read each transcript before accepting a scenario." >&2
exit "$overall_fail"
