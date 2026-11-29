#!/usr/bin/env bash
set -euo pipefail

# wip-beads.sh — batch Bead governance processor (CSV-driven, wip-hier style)
# Default: dry-run report. --apply writes through bd note/update.
# CSV columns: id,title,status,issue_type,priority,parent_id,labels,dep_count

readonly PROG="${0##*/}"
START_TS="$(date -Iseconds)"
readonly START_TS
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
readonly LOGDIR="${XDG_STATE_HOME:-${HOME}/.local/state}/wip-beads"
readonly CSV_DEFAULT="./wip-beads-open.csv"

die() { printf 'erro: %s\n' "$*" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }
have bd || die "bd nao encontrado no PATH"
have jq || die "jq nao encontrado no PATH"
mkdir -p "${LOGDIR}"

usage() {
  cat <<EOF
${PROG} — batch bead governance processor

  ${PROG} [--csv <file>] [--beads <id1,id2,...>] [--limits <n>] [--mode <mode>] [--apply] [--map <file>] [--dry-run] [--json-report <file>]

Modes (--mode):
  collect     compara status/parent do CSV com bd e anota divergencias
  classify    remove parent de bug/hotfix e relata parent ausente nos demais tipos
  align       re-parent para epics canonicos; valida alinhamento
  unblock     relata tipos e estados das relacoes de dependencia observadas
  title       melhora titulos/tags de forma padronizada
  deferred    anota pendencia de revalidacao de beads deferred
  all         executa todos os modos em ciclo

Paths:
  --csv           CSV de entrada (default: ${CSV_DEFAULT})
  --beads         lista separada por virgula de IDs (default: todos do CSV)
  --limits        limite de beads por lote (default: 25)
  --apply         executa mutacoes (bd write); default = dry-run
  --map           CSV de mapping para align (colunas: bead_id,desired_parent)
  --dry-run       explicita dry-run (default)
  --json-report   escreve resumo JSON de cada modo (counts por acao)

Logs: ${LOGDIR}/<ts>-<pid>-<mode>.log e ${LOGDIR}/latest.log
EOF
}

CSV_FILE="${CSV_DEFAULT}"
MODE="collect"
APPLY=0
LIMITS=25
BEADS=""
MAP_FILE=""
DRY_RUN=1
JSON_REPORT=""
INVOCATION=("$0" "$@")

while [[ $# -gt 0 ]]; do
  case "$1" in
    --csv|--beads|--limits|--mode|--map|--json-report)
      [[ $# -ge 2 ]] || die "$1 requer um valor"
      ;;
  esac
  case "$1" in
    --csv) CSV_FILE="$2"; shift 2 ;;
    --beads) BEADS="$2"; shift 2 ;;
    --limits) LIMITS="$2"; shift 2 ;;
    --mode) MODE="$2"; shift 2 ;;
    --apply) APPLY=1; DRY_RUN=0; shift ;;
    --map) MAP_FILE="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; APPLY=0; shift ;;
    --json-report) JSON_REPORT="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) die "flag desconhecida: $1" ;;
  esac
done

case "${MODE}" in
  collect|classify|align|unblock|title|deferred|all) ;;
  *) die "modo desconhecido: ${MODE}" ;;
esac
[[ "${LIMITS}" =~ ^[0-9]+$ ]] || die "--limits deve ser um inteiro positivo"
canonical_limits="${LIMITS#"${LIMITS%%[!0]*}"}"
[[ -n "${canonical_limits}" ]] || die "--limits deve ser maior que zero"
LIMITS=$((10#${canonical_limits}))
[[ "${LIMITS}" == "${canonical_limits}" ]] || die "--limits excede a aritmetica do shell"
LOG="${LOGDIR}/${START_TS}-${BASHPID}-${MODE}.log"
exec > >(tee "${LOG}") 2>&1
ln -sf "$(basename "${LOG}")" "${LOGDIR}/latest.log"

BEAD_IDS=()
declare -A CSV_STATUS CSV_PARENT ALIGN_MAP

ACTIVE_MODE="${MODE}"
FAILURE_EXIT=0
FAILURE_COMMAND=()
EFFECT="none"
NOTE_FILE=""
trap '[[ -z "${NOTE_FILE}" ]] || rm -f -- "${NOTE_FILE}"' EXIT

# JSON report accumulator
declare -A REPORT_COUNTS
REPORT_COUNTS[processed]=0
REPORT_COUNTS[mutated]=0
REPORT_COUNTS[errors]=0
REPORT_COUNTS[skipped]=0

# ---------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------
log_cmd() {
  local mode="$1"
  shift
  printf '  [CMD %s]' "${mode}" >&2
  printf ' %q' "$@" >&2
  printf '\n' >&2
}

write_json_report() {
  [[ -z "${JSON_REPORT}" ]] && return 0
  local mode="$1"
  local -n counts=$2
  jq -cn \
    --arg mode "${mode}" \
    --arg timestamp "$(date -Iseconds)" \
    --arg receipt "${LOG}" \
    --arg effect "${EFFECT}" \
    --argjson processed "${counts[processed]}" \
    --argjson mutated "${counts[mutated]}" \
    --argjson errors "${counts[errors]}" \
    --argjson skipped "${counts[skipped]}" \
    --argjson failure_exit "${FAILURE_EXIT}" \
    --args \
    '{mode: $mode, timestamp: $timestamp, processed: $processed, mutated: $mutated,
      errors: $errors, skipped: $skipped, receipt: $receipt,
      failure: (if $failure_exit == 0 then null else
        {command: $ARGS.positional, exit: $failure_exit, effect: $effect} end)}' \
    -- "${FAILURE_COMMAND[@]}" >> "${JSON_REPORT}"
}

print_summary() {
  printf '\n--- RESUMO %s: processed=%d mutated=%d errors=%d skipped=%d ---\n' \
    "$1" "${REPORT_COUNTS[processed]}" "${REPORT_COUNTS[mutated]}" \
    "${REPORT_COUNTS[errors]}" "${REPORT_COUNTS[skipped]}"
}

fail_mode() {
  local status="$1"
  shift
  FAILURE_EXIT="${status}"
  FAILURE_COMMAND=("$@")
  if [[ "${EFFECT}" == write_succeeded_readback_pending ]]; then
    EFFECT="write_succeeded_readback_failed"
  fi
  ((REPORT_COUNTS[errors]+=1))
  printf '  [ERROR %s] exit=%d effect=%s\n' "${ACTIVE_MODE}" "${status}" "${EFFECT}" >&2
  log_cmd "${ACTIVE_MODE}" "$@"
  print_summary "${ACTIVE_MODE}"
  if ! write_json_report "${ACTIVE_MODE}" REPORT_COUNTS; then
    printf 'erro: recibo JSON nao foi gravado; causa original exit=%d\n' "${status}" >&2
  fi
  exit "${status}"
}

reset_counts() {
  REPORT_COUNTS[processed]=0
  REPORT_COUNTS[mutated]=0
  REPORT_COUNTS[errors]=0
  REPORT_COUNTS[skipped]=0
  FAILURE_EXIT=0
  FAILURE_COMMAND=()
  EFFECT="none"
}

read_csv_json() {
  python3 -B - "$1" "$2" "${SCRIPT_DIR}" <<'PY'
import csv
import json
import sys

sys.path.insert(0, sys.argv[3])
from bd_json_to_csv import COLUMNS

columns = COLUMNS if sys.argv[2] == "inventory" else ["bead_id", "desired_parent"]
with open(sys.argv[1], encoding="utf-8", newline="") as stream:
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != columns:
        raise SystemExit(f"{sys.argv[1]}: expected CSV columns {columns}")
    rows = list(reader)
seen = set()
for row in rows:
    if None in row or any(value is None or "\0" in value for value in row.values()):
        raise SystemExit(f"{sys.argv[1]}: malformed CSV row")
    identifier = row[columns[0]]
    if not identifier or identifier in seen:
        raise SystemExit(f"{sys.argv[1]}: empty or repeated ID {identifier!r}")
    seen.add(identifier)
json.dump(rows, sys.stdout)
PY
}

load_inputs() {
  local rows entries id encoded row
  if [[ -z "${BEADS}" || "${MODE}" == collect || "${MODE}" == all ]]; then
    if [[ ! -f "${CSV_FILE}" ]]; then
      printf 'erro: CSV de inventario ausente: %s\n' "${CSV_FILE}" >&2
      fail_mode 1 "${INVOCATION[@]}"
    fi
    if rows="$(read_csv_json "${CSV_FILE}" inventory)"; then
      entries="$(jq -r '.[] | [.id, (. | @base64)] | @tsv' <<< "${rows}")"
      while IFS=$'\t' read -r id encoded; do
        [[ -n "${id}" ]] || continue
        row="$(printf '%s' "${encoded}" | base64 --decode)"
        CSV_STATUS["${id}"]="$(jq -r '.status' <<< "${row}")"
        CSV_PARENT["${id}"]="$(jq -r '.parent_id' <<< "${row}")"
        BEAD_IDS+=("${id}")
      done <<< "${entries}"
    else
      fail_mode "$?" python3 -B - "${CSV_FILE}" inventory "${SCRIPT_DIR}"
    fi
  fi

  if [[ -n "${BEADS}" ]]; then
    IFS=',' read -r -a BEAD_IDS <<< "${BEADS}"
  fi
  local -A selected=()
  for id in "${BEAD_IDS[@]}"; do
    [[ -n "${id}" && -z "${selected[${id}]:-}" ]] || {
      printf 'erro: ID vazio ou repetido: %s\n' "${id}" >&2
      fail_mode 1 "${INVOCATION[@]}"
    }
    selected["${id}"]=1
    if [[ "${MODE}" == collect || "${MODE}" == all ]]; then
      [[ -n "${CSV_STATUS[${id}]+present}" ]] || {
        printf 'erro: ID selecionado ausente no CSV: %s\n' "${id}" >&2
        fail_mode 1 "${INVOCATION[@]}"
      }
    fi
  done

  if [[ -n "${MAP_FILE}" ]]; then
    if rows="$(read_csv_json "${MAP_FILE}" map)"; then
      entries="$(jq -r '.[] | [.bead_id, (. | @base64)] | @tsv' <<< "${rows}")"
      while IFS=$'\t' read -r id encoded; do
        [[ -n "${id}" ]] || continue
        row="$(printf '%s' "${encoded}" | base64 --decode)"
        ALIGN_MAP["${id}"]="$(jq -r '.desired_parent' <<< "${row}")"
      done <<< "${entries}"
    else
      fail_mode "$?" python3 -B - "${MAP_FILE}" map "${SCRIPT_DIR}"
    fi
  fi
}

report_skip() {
  printf '  [SKIP %s] %s: %s\n' "$1" "$2" "$3"
  ((REPORT_COUNTS[skipped]+=1))
}

verify_mutation() {
  local id="$1" kind="$2" expected="$3" before="$4"
  if [[ "${kind}" == note ]]; then
    jq -e --arg note "${expected}" --argjson before "${before}" '
      (.notes // "") as $after | ($before.notes // "") as $prior
      | ($after | startswith($prior))
        and ($after[($prior | length):] | contains($note))
    ' <<< "${BEAD_JSON_CACHE[${id}]}" >/dev/null
  else
    jq -e --argjson expected "${expected}" '
      . as $after | $expected | to_entries
      | all(.[]; .key as $field | .value as $value
        | if $field == "labels" then
            ($after[$field] // [] | sort) == ($value | sort)
          else $after[$field] == $value end)
    ' <<< "${BEAD_JSON_CACHE[${id}]}" >/dev/null
  fi
}

mutate_note() {
  local id="$1" mode="$2" note="$3"
  if [[ ${APPLY} -eq 0 ]]; then
    mutate "${id}" "${mode}" note "${note}" bd note "${id}" "${note}"$'\n'
    return
  fi
  NOTE_FILE="$(mktemp "${LOGDIR}/note.XXXXXX")"
  printf '%s\n' "${note}" > "${NOTE_FILE}"
  mutate "${id}" "${mode}" note "${note}" bd note "${id}" --file "${NOTE_FILE}"
  rm -f -- "${NOTE_FILE}"
  NOTE_FILE=""
}

mutate() {
  local id="$1"
  local mode="$2"
  local kind="$3" expected="$4"
  local before current
  shift 4
  if [[ ${APPLY} -eq 1 ]]; then
    EFFECT="not_started"
    before="$(jq -Sc '.' <<< "${BEAD_JSON_CACHE[${id}]}")"
    cache_batch "${id}"
    current="$(jq -Sc '.' <<< "${BEAD_JSON_CACHE[${id}]}")"
    if [[ "${before}" != "${current}" ]]; then
      printf 'erro: bead %s mudou desde o snapshot; decisao nao aplicada\n' "${id}" >&2
      fail_mode 1 "${INVOCATION[@]}"
    fi
    log_cmd "${mode}" "$@"
    EFFECT="write_outcome_unknown"
    if "$@"; then
      ((REPORT_COUNTS[mutated]+=1))
      EFFECT="write_succeeded_readback_pending"
      cache_batch "${id}"
      if verify_mutation "${id}" "${kind}" "${expected}" "${before}"; then
        EFFECT="write_succeeded_readback_verified"
        printf '  [APPLIED %s] %s\n' "${mode}" "${id}"
      else
        local status="$?"
        EFFECT="write_succeeded_postcondition_failed"
        printf 'erro: pos-condicao nao confirmada para %s\n' "${id}" >&2
        fail_mode "${status}" "${INVOCATION[@]}"
      fi
    else
      fail_mode "$?" "$@"
    fi
  else
    printf '  [DRY-RUN %s] %s:' "${mode}" "${id}"
    printf ' %q' "$@"
    printf '\n'
    ((REPORT_COUNTS[mutated]+=1))
  fi
}

declare -A BEAD_JSON_CACHE

cache_batch() {
  local snapshot requested entries id encoded
  local query="if type != \"array\" then error(\"bd show JSON must be an array\")
    elif ([.[].id] | sort) != (\$requested | sort) then
      error(\"bd show returned IDs do not match requested IDs\")
    else .[] | [.id, (. | @base64)] | @tsv end"
  requested="$(jq -cn --args '$ARGS.positional' -- "$@")"
  log_cmd "${ACTIVE_MODE}" bd show "$@" --json
  if snapshot="$(bd show "$@" --json)"; then
    if entries="$(jq -er --argjson requested "${requested}" "${query}" <<< "${snapshot}")"; then
      while IFS=$'\t' read -r id encoded; do
        BEAD_JSON_CACHE["${id}"]="$(printf '%s' "${encoded}" | base64 --decode)"
      done <<< "${entries}"
    else
      fail_mode "$?" jq -er --argjson requested "${requested}" "${query}"
    fi
  else
    local status="$?"
    [[ -z "${snapshot}" ]] || printf '%s\n' "${snapshot}" >&2
    fail_mode "${status}" bd show "$@" --json
  fi
}

load_bead_json_cache() {
  local -a chunk=()
  local id
  BEAD_JSON_CACHE=()
  # Preload only the beads this run processes. A full-corpus `bd list --all`
  # hydrates every ephemeral wisp and hangs the batch (bounded ledger reads).
  for id in "${BEAD_IDS[@]}"; do
    chunk+=("${id}")
    if [[ ${#chunk[@]} -ge 200 ]]; then
      cache_batch "${chunk[@]}"
      chunk=()
    fi
  done
  [[ ${#chunk[@]} -gt 0 ]] && cache_batch "${chunk[@]}"
  return 0
}

get_bead_json() {
  printf '%s' "${BEAD_JSON_CACHE[$1]}"
}

get_bead_field() {
  local id="$1"
  local field="$2"
  get_bead_json "${id}" | jq -r ".${field} // empty"
}

# ---------------------------------------------------------------
# Mode: collect
# ---------------------------------------------------------------
mode_collect() {
  local id="$1"
  local note_ts; note_ts="$(date -Iseconds)"

  # Get current status and parent from bd
  local curr_status curr_parent
  curr_status=$(get_bead_field "${id}" "status")
  curr_parent=$(get_bead_field "${id}" "parent")

  local csv_status="${CSV_STATUS[${id}]:-}"
  local csv_parent="${CSV_PARENT[${id}]:-}"

  local changed=0
  [[ "${curr_status}" != "${csv_status}" ]] && changed=1
  [[ "${curr_parent}" != "${csv_parent}" ]] && changed=1

  if [[ ${changed} -eq 1 ]]; then
    local note="WORKSPACE SYNC ${note_ts} (wip-beads.sh collect): snapshot bd comparado ao CSV ${CSV_FILE}; status ${csv_status} -> ${curr_status}; parent ${csv_parent} -> ${curr_parent}; receipt=${LOG}."
    mutate_note "${id}" "collect" "${note}"
  else
    report_skip "collect" "${id}" "status/parent inalterados (bd=${curr_status}/${curr_parent}, csv=${csv_status}/${csv_parent})"
  fi
}

# ---------------------------------------------------------------
# Mode: classify
# ---------------------------------------------------------------
mode_classify() {
  local id="$1"
  local issue_type
  issue_type=$(get_bead_field "${id}" "issue_type")
  local parent_now
  parent_now=$(get_bead_field "${id}" "parent")

  case "${issue_type}" in
    bug|bugfix|hotfix)
      if [[ -n "${parent_now}" ]]; then
        printf '  [classify] %s: %s com parent=%s -> remover parent\n' "${id}" "${issue_type}" "${parent_now}"
        mutate "${id}" "classify" fields '{"parent":null}' bd update "${id}" --parent ""
      else
        report_skip "classify" "${id}" "bug/hotfix sem parent OK"
      fi
      ;;
    feature|task|chore|decision|epic|convoy|gate|rig)
      if [[ -z "${parent_now}" && "${issue_type}" != "epic" ]]; then
        printf '  [classify] %s: %s sem parent (epic esperado)\n' "${id}" "${issue_type}"
      else
        report_skip "classify" "${id}" "${issue_type} parent OK (${parent_now})"
      fi
      ;;
    *)
      report_skip "classify" "${id}" "tipo desconhecido: ${issue_type}"
      ;;
  esac
}

# ---------------------------------------------------------------
# Mode: align
# ---------------------------------------------------------------
mode_align() {
  local id="$1"
  local issue_type
  issue_type=$(get_bead_field "${id}" "issue_type")
  local curr_parent
  curr_parent=$(get_bead_field "${id}" "parent")

  local desired_parent="${ALIGN_MAP[${id}]:-}"

  if [[ -n "${desired_parent}" ]]; then
    if [[ "${curr_parent}" != "${desired_parent}" ]]; then
      printf '  [align] %s: parent atual=%s desejado=%s\n' "${id}" "${curr_parent:-vazio}" "${desired_parent}"
      local expected
      expected="$(jq -cn --arg parent "${desired_parent}" '{parent: $parent}')"
      mutate "${id}" "align" fields "${expected}" bd update "${id}" --parent "${desired_parent}"
    else
      report_skip "align" "${id}" "parent ja alinhado (${curr_parent})"
    fi
  elif [[ "${issue_type}" != "epic" && -z "${curr_parent}" ]]; then
    printf '  [align] %s: %s sem parent (map nao fornecido)\n' "${id}" "${issue_type}"
    report_skip "align" "${id}" "sem map para definir parent desejado"
  else
    report_skip "align" "${id}" "OK (parent=${curr_parent})"
  fi
}

# ---------------------------------------------------------------
# Mode: unblock
# ---------------------------------------------------------------
mode_unblock() {
  local id="$1"
  local status
  status=$(get_bead_field "${id}" "status")

  if [[ "${status}" != "blocked" ]]; then
    report_skip "unblock" "${id}" "status=${status} (nao blocked)"
    return
  fi

  # The native list includes blocking and non-blocking relationship types.
  local deps_json
  log_cmd unblock bd dep list "${id}" --json
  if deps_json="$(bd dep list "${id}" --json)"; then
    :
  else
    local status="$?"
    [[ -z "${deps_json}" ]] || printf '%s\n' "${deps_json}" >&2
    fail_mode "${status}" bd dep list "${id}" --json
  fi
  local query="if type != \"array\" then error(\"bd dep list JSON must be an array\")
    else \"  [unblock] \\(\$id): \\(length) relacoes observadas; prontidao nao avaliada\",
      (.[] | \"  [unblock] \\(\$id): \\(tojson)\") end"
  local observed
  if observed="$(jq -er --arg id "${id}" "${query}" <<< "${deps_json}")"; then
    printf '%s\n' "${observed}"
  else
    fail_mode "$?" jq -er --arg id "${id}" "${query}"
  fi
}

# ---------------------------------------------------------------
# Mode: title
# ---------------------------------------------------------------
normalize_title() {
  local title="$1"
  # Preserve existing [scope] prefix
  local scope_prefix=""
  if [[ "${title}" =~ ^\[([^]]+)\]\ (.*)$ && "${BASH_REMATCH[1],,}" != wip ]]; then
    scope_prefix="[${BASH_REMATCH[1]}] "
    title="${BASH_REMATCH[2]}"
  fi
  # Remove WIP/wip prefixes (case insensitive, with or without brackets/parens)
  title="${title#[Ww][Ii][Pp][[:space:]]*}"
  title="${title#\[[Ww][Ii][Pp]\][[:space:]]*}"
  title="${title#\([Ww][Ii][Pp]\)[[:space:]]*}"
  # Collapse multiple spaces
  title="$(printf '%s\n' "${title}" | sed 's/[[:space:]]\+/ /g' | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
  printf '%s\n' "${scope_prefix}${title}"
}

normalize_labels() {
  jq -c 'map(gsub("^\\s+|\\s+$"; "")) | map(select(length > 0)) | unique' <<< "$1"
}

mode_title() {
  local id="$1"
  local curr_title curr_labels
  curr_title=$(get_bead_field "${id}" "title")
  curr_labels=$(get_bead_json "${id}" | jq -c '.labels // [] | sort')

  local new_title new_labels
  new_title=$(normalize_title "${curr_title}")
  new_labels=$(normalize_labels "${curr_labels}")

  if [[ "${curr_title}" != "${new_title}" || "${curr_labels}" != "${new_labels}" ]]; then
    printf '  [title] %s: titulo alterado\n' "${id}"
    printf '    OLD: %s\n' "${curr_title}"
    printf '    NEW: %s\n' "${new_title}"
    if [[ "${curr_labels}" != "${new_labels}" ]]; then
      printf '    LABELS: %s -> %s\n' "${curr_labels}" "${new_labels}"
    fi
    local -a cmd=(bd update "${id}" --title "${new_title}")
    if [[ "${curr_labels}" != "${new_labels}" ]]; then
      local labels_csv
      labels_csv="$(jq -r '@csv' <<< "${new_labels}")"
      cmd+=(--set-labels "${labels_csv}")
    fi
    local expected
    expected="$(jq -cn --arg title "${new_title}" --argjson labels "${new_labels}" '{title: $title, labels: $labels}')"
    mutate "${id}" "title" fields "${expected}" "${cmd[@]}"
  else
    report_skip "title" "${id}" "ja padronizado"
  fi
}

# ---------------------------------------------------------------
# Mode: deferred
# ---------------------------------------------------------------
mode_deferred() {
  local id="$1"
  local status
  status=$(get_bead_field "${id}" "status")

  if [[ "${status}" != "deferred" ]]; then
    report_skip "deferred" "${id}" "status=${status} (nao deferred)"
    return
  fi

  local assignee
  assignee=$(get_bead_field "${id}" "assignee")

  local note; note="REVALIDACAO DEFERRED $(date -Iseconds) (wip-beads.sh deferred): status observado=deferred; Assignee: ${assignee:-sem assignee}; decisao de reabrir ou manter deferred pendente; receipt=${LOG}."

  printf '  [deferred] %s: status=deferred, assignee=%s\n' "${id}" "${assignee:-vazio}"
  mutate_note "${id}" "deferred" "${note}"
}

# ---------------------------------------------------------------
# Main batch loop
# ---------------------------------------------------------------
load_inputs
total=${#BEAD_IDS[@]}
printf 'MODE=%s APPLY=%s DRY_RUN=%s total=%d limits=%d\n' "${MODE}" "${APPLY}" "${DRY_RUN}" "${total}" "${LIMITS}"

if [[ ${APPLY} -eq 1 && ${total} -gt 0 ]]; then
  for preflight in context ping; do
    log_cmd preflight bd "${preflight}" --json
    if bd "${preflight}" --json; then
      :
    else
      fail_mode "$?" bd "${preflight}" --json
    fi
  done
fi

# For 'all' mode, run each mode sequentially
MODES_TO_RUN=()
if [[ "${MODE}" == "all" ]]; then
  MODES_TO_RUN=(collect classify align unblock title deferred)
else
  MODES_TO_RUN=("${MODE}")
fi

for run_mode in "${MODES_TO_RUN[@]}"; do
  ACTIVE_MODE="${run_mode}"
  reset_counts
  load_bead_json_cache
  printf '\n=== MODO: %s ===\n' "${run_mode}"

  batch=0
  for (( i=0; i<total; i+=LIMITS )); do
    batch=$((batch+1))
    slice=("${BEAD_IDS[@]:i:LIMITS}")
    printf '\n--- BATCH %d (%d beads) ---\n' "${batch}" "${#slice[@]}"
    for id in "${slice[@]}"; do
      ((REPORT_COUNTS[processed]+=1))
      case "${run_mode}" in
        collect) mode_collect "${id}" ;;
        classify) mode_classify "${id}" ;;
        align) mode_align "${id}" ;;
        unblock) mode_unblock "${id}" ;;
        title) mode_title "${id}" ;;
        deferred) mode_deferred "${id}" ;;
      esac
    done
  done

  print_summary "${run_mode}"
  write_json_report "${run_mode}" REPORT_COUNTS
done

printf '\n%s: %d beads, %d batches. logs=%s\n' "${PROG}" "${total}" "${batch}" "${LOG}"
