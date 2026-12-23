#!/bin/sh
# JetStream targeted recovery v1.1 - T1600G-52PS V4 MIB 20180716
# Read-only GET and GETNEXT. Embedded manifest; no MIB installation required.
HOST=${SNMP_HOST:?Set SNMP_HOST to your switch IP}
PORT=161
USERNAME=${SNMP_USERNAME:?Set SNMP_USERNAME to your read-only SNMP user}
OUTPUT=/config
SECRETS=/config/secrets.yaml
SNMP_TIMEOUT=10
SNMP_RETRIES=0
BRANCH_TIMEOUT=300
BRANCH_DELAY=5
HEARTBEAT=5
MAX_CONSECUTIVE_TIMEOUTS=5
CONSECUTIVE_TIMEOUTS=0
STANDARD_FILE="$OUTPUT/jetstream_mib_standard_walk.txt"
PRIVATE_FILE="$OUTPUT/jetstream_mib_private_walk.txt"
ERROR_FILE="$OUTPUT/jetstream_mib_walk_errors.txt"
for CMD in snmpget snmpwalk awk timeout mktemp date sleep cat mv rm mkdir chmod; do
    command -v "$CMD" >/dev/null 2>&1 || { echo "Error: $CMD is not installed."; exit 1; }
done
[ -r "$SECRETS" ] || { echo 'Error: Cannot read secrets.yaml.'; exit 1; }
get_secret() {
    awk -v key="$1" '
        $0 ~ "^" key ":[[:space:]]*" {
            sub("^[^:]*:[[:space:]]*", "")
            sub(/\r$/, "")
            sub(/[[:space:]]+$/, "")
            if ($0 ~ /^".*"$/ || $0 ~ /^\047.*\047$/) $0=substr($0,2,length($0)-2)
            print; exit
        }' "$SECRETS"
}
AUTH_KEY=$(get_secret example_snmp_auth_key)
PRIV_KEY=$(get_secret example_snmp_priv_key)
[ -n "$AUTH_KEY" ] && [ -n "$PRIV_KEY" ] || { echo 'Error: SNMP credentials not found.'; exit 1; }
umask 077
PROGRESS_FILE="$OUTPUT/jetstream_mib_walk_progress.txt"
LOCK="$OUTPUT/.jetstream_mib_walk.lock"
mkdir "$LOCK" 2>/dev/null || { echo "Error: Another scan is running or a stale lock exists: $LOCK"; exit 1; }
PID=''
cleanup() { if [ -n "$PID" ]; then kill "$PID" 2>/dev/null; wait "$PID" 2>/dev/null; fi; rm -rf "$LOCK"; unset AUTH_KEY PRIV_KEY; }
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
for FILE in "$STANDARD_FILE" "$PRIVATE_FILE" "$ERROR_FILE" "$PROGRESS_FILE"; do
    [ -f "$FILE" ] || { echo "Missing existing file: $FILE"; exit 1; }
done
TEMP_FILE="$LOCK/result"
PHASE=recovery
CYCLE=$(awk -F'|' 'NR==1 {print $3+1}' "$PROGRESS_FILE")
# Keep original progress header unchanged; record targeted attempts by cycle.
cat > "$LOCK/targets" <<'TARGETS'
get|.1.3.6.1.4.1.11863.6.56.1.1.1.1.0|tplink-powerOverEthernet|tpSystemPowerLimit|read-write
get|.1.3.6.1.4.1.11863.6.56.1.1.1.3.0|tplink-powerOverEthernet|tpSystemPowerConsumption|read-only
get|.1.3.6.1.4.1.11863.6.56.1.1.1.4.0|tplink-powerOverEthernet|tpSystemPowerRemain|read-only
walk|.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.2|tplink-powerOverEthernet|tpPoePortStatus|read-write
walk|.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.3|tplink-powerOverEthernet|tpPoePriority|read-write
walk|.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.4|tplink-powerOverEthernet|tpPoePowerLimit|read-write
walk|.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.7|tplink-powerOverEthernet|tpPoePower|read-only
walk|.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.8|tplink-powerOverEthernet|tpPoeCurrent|read-only
walk|.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.9|tplink-powerOverEthernet|tpPoeVoltage|read-only
walk|.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.10|tplink-powerOverEthernet|tpPoeClass|read-only
walk|.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.11|tplink-powerOverEthernet|tpPoePowerStatus|read-only
walk|.1.3.6.1.4.1.11863.6.58.1.4.1.2|tplink-dldp|tpDldpState|read-write
walk|.1.3.6.1.4.1.11863.6.58.1.4.1.3|tplink-dldp|tpDldpProtocolState|read-only
walk|.1.3.6.1.4.1.11863.6.58.1.4.1.4|tplink-dldp|tpDldpLinkState|read-only
walk|.1.3.6.1.4.1.11863.6.58.1.4.1.5|tplink-dldp|tpDldpNeighborState|read-only
walk|.1.3.6.1.4.1.11863.6.9.1.3.2.1.3|tplink-lag|tpLacpPortPriority|read-write
walk|.1.3.6.1.4.1.11863.6.9.1.3.2.1.4|tplink-lag|tpLacpMode|read-only
walk|.1.3.6.1.4.1.11863.6.9.1.3.2.1.5|tplink-lag|tpLacpChan|read-only
TARGETS
# Rebuild tracking for all objects from the existing result files, not just targets.
cat > "$LOCK/parse.awk" <<'AWK'
function emit(   s) {
    if (oid=="") return
    s="interrupted"
    if (finished && rc!="") s=(rc==0 ? (n>0 ? "completed" : "empty") : "failed")
    if (interrupted) s="interrupted"
    print oid "|" s "|" n "|" cycle "|" rc "|" module "|" object
}
function reset() { oid=""; rc=""; n=0; finished=0; interrupted=0; cycle=0; module=""; object="" }
FNR==1 {emit(); reset()}
/^==================================================$/ {emit(); reset(); next}
/^MIB: / {module=substr($0,6)}
/^Object: / {object=substr($0,9)}
/^OID: / {oid=substr($0,6)}
/^Recovery cycle: / {cycle=substr($0,17)+0}
/^Exit code: / {rc=substr($0,12)}
/^Finished: / {finished=1}
/^Interrupted before completion/ {interrupted=1}
/^\.[0-9.]+[[:space:]]*=/ && !/ = (No Such Object|No Such Instance|No more variables available|End of MIB)/ {n++}
END {emit()}
AWK
rebuild_tracking() {
    awk -f "$LOCK/parse.awk" "$STANDARD_FILE" "$PRIVATE_FILE" > "$LOCK/records" || return 1
    # A legacy error report may have survived an earlier run.
    # Main output blocks are authoritative, so stale recovered errors vanish.
    { printf '%s\n' "$ORIGINAL_HEADER"; awk -F'|' '
        FILENAME==ARGV[1] {state[$1]=$2; count[$1]=$3; cyc[$1]=$4; next}
        {o=$2; print o "|" (o in state?state[o]:"pending") "|" (count[o]+0) "|" (cyc[o]+0)}
    ' "$LOCK/records" "$LOCK/manifest"; } > "$LOCK/progress.new" || return 1
    mv "$LOCK/progress.new" "$PROGRESS_FILE" || return 1
    # Rebuild outstanding errors from the latest failed result blocks;
    # no raw output is stored in RAM. The file is never deleted.
    awk -F'|' 'FILENAME==ARGV[1] {if ($2=="failed" || ($2=="interrupted" && $4>0)) bad[$1]=1; next}
        FNR==1 {show=0; header=""}
        /^==================================================$/ {show=0; header=""; next}
        /^MIB: / || /^Object: / {header=header $0 "\n"; next}
        /^OID: / {o=substr($0,6); show=(o in bad); if(show) printf "\n%s%s\n",header,$0; next}
        show && !/^\.[0-9.]+[[:space:]]*=/ {print}
    ' "$PROGRESS_FILE" "$STANDARD_FILE" "$PRIVATE_FILE" > "$LOCK/errors.new" || return 1
    mv "$LOCK/errors.new" "$ERROR_FILE" || return 1
    return 0
}
save_object() {
    outcome="$1"
    awk -v target="$OID" '
        /^==================================================$/ {if(hit) print start,NR-1; start=NR; hit=0}
        $0=="OID: " target {hit=1}
        END{if(hit) print start,NR}
    ' "$FILE" > "$LOCK/skipranges" || return 1
    awk 'FILENAME==ARGV[1] {lo[++n]=$1; hi[n]=$2; next}
        {while(i<n && FNR>hi[i+1])i++; if(i==n || FNR<lo[i+1]) print}
    ' "$LOCK/skipranges" "$FILE" > "$LOCK/output.new" || return 1
    COUNT=$(count_oids "$TEMP_FILE")
    {
        printf '\n==================================================\nMIB: %s\nObject: %s\nOID: %s\nAccess: %s\nMethod: %s\nStarted: %s\nRecovery cycle: %s\n' "$MODULE" "$OBJECT" "$OID" "$ACCESS" "$METHOD" "$OBJECT_STARTED" "$CYCLE"
        cat "$TEMP_FILE"
        printf '\nRetrieved values: %s\nExit code: %s\nFinished: %s\n' "$COUNT" "$RESULT" "$(date)"
    } >> "$LOCK/output.new" || return 1
    mv "$LOCK/output.new" "$FILE" || return 1
}
count_oids() {
    awk '/^\.[0-9.]+[[:space:]]*=/ && !/ = (No Such Object|No Such Instance|No more variables available|End of MIB)/ {n++} END {print n+0}' "$1"
}

ORIGINAL_HEADER=$(head -n 1 "$PROGRESS_FILE")
awk -F'|' 'NR>1 {print "keep|" $1}' "$PROGRESS_FILE" > "$LOCK/manifest"
rebuild_tracking || exit 1
FILE=$PRIVATE_FILE
N=0; SUCCESS=0; EMPTY=0; FAILED=0; SKIPPED=0
while IFS='|' read -r METHOD OID MODULE OBJECT ACCESS; do
    N=$((N+1))
    STATE=$(awk -F'|' -v o="$OID" '$1==o {print $2; exit}' "$PROGRESS_FILE")
    case "$STATE" in completed|empty) SKIPPED=$((SKIPPED+1)); echo "[$N/18] $OBJECT: already recovered"; continue;; esac
    printf '[%s/18] %s ... ' "$N" "$OBJECT"
    OBJECT_STARTED=$(date)
    CMD=snmpwalk; [ "$METHOD" = get ] && CMD=snmpget
    timeout "$BRANCH_TIMEOUT" "$CMD" -v3 -l authPriv -u "$USERNAME" -a SHA -A "$AUTH_KEY" -x DES -X "$PRIV_KEY" -t "$SNMP_TIMEOUT" -r "$SNMP_RETRIES" -On "$HOST:$PORT" "$OID" > "$TEMP_FILE" 2>&1 &
    PID=$!; wait "$PID"; RESULT=$?; PID=''
    # Preserve any previous partial results when the new attempt fails.
    if [ "$RESULT" -ne 0 ]; then
        awk -v o="$OID" '/^==================================================$/ {hit=0} $0=="OID: " o {hit=1} hit && /^\.[0-9.]+[[:space:]]*=/ && !/ = (No Such Object|No Such Instance|No more variables available|End of MIB)/ {print}' "$FILE" > "$LOCK/oldvalues"
        awk 'FILENAME==ARGV[1] {old[$1]=$0; next} /^\.[0-9.]+[[:space:]]*=/ {delete old[$1]} {print} END {for(k in old) print old[k]}' "$LOCK/oldvalues" "$TEMP_FILE" > "$LOCK/merged" && mv "$LOCK/merged" "$TEMP_FILE" || exit 1
    fi
    save_object || exit 1
    rebuild_tracking || exit 1
    if [ "$RESULT" -eq 0 ]; then
        CONSECUTIVE_TIMEOUTS=0
        if [ "$COUNT" -gt 0 ]; then SUCCESS=$((SUCCESS+1)); echo "$COUNT values"; else EMPTY=$((EMPTY+1)); echo 'empty response'; fi
    else
        FAILED=$((FAILED+1)); echo "failed ($RESULT)"
        if [ "$RESULT" -eq 124 ] || grep -iEq 'timeout|no response from' "$TEMP_FILE"; then CONSECUTIVE_TIMEOUTS=$((CONSECUTIVE_TIMEOUTS+1)); else CONSECUTIVE_TIMEOUTS=0; fi
    fi
    if [ "$CONSECUTIVE_TIMEOUTS" -ge "$MAX_CONSECUTIVE_TIMEOUTS" ]; then echo 'Stopped after five consecutive timeouts.'; break; fi
    [ "$N" -eq 18 ] || sleep "$BRANCH_DELAY"
done < "$LOCK/targets"
printf '\nRecovered with values: %s | Empty: %s | Failed: %s | Skipped: %s | Not attempted: %s\n' "$SUCCESS" "$EMPTY" "$FAILED" "$SKIPPED" "$((18-N))"
[ "$FAILED" -eq 0 ]
