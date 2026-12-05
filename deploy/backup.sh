#!/bin/sh
# PostgreSQL backups for EVE'S ARTS Academy.
#   backup.sh           take one backup now
#   backup.sh --loop    take one backup every day at BACKUP_HOUR_UTC (used by the `backup` compose service)
# Connection comes from the standard PG* variables. Each dump is custom format (-Fc, compressed) and is verified
# with pg_restore --list before older dumps are pruned, so a broken dump never replaces a good one.
set -eu

DIR="${BACKUP_DIR:-/backups}"
KEEP="${BACKUP_RETENTION_DAYS:-14}"
HOUR="${BACKUP_HOUR_UTC:-23}"

take_backup() {
	mkdir -p "$DIR"
	stamp="$(date -u +%Y%m%d-%H%M%S)"
	tmp="$DIR/.academy-$stamp.dump.partial"
	out="$DIR/academy-$stamp.dump"
	echo "[backup] $(date -u +%FT%TZ) dumping $PGDATABASE"
	if ! pg_dump --format=custom --no-owner --file="$tmp"; then
		rm -f "$tmp"
		echo "[backup] FAILED: pg_dump" >&2
		return 1
	fi
	if ! pg_restore --list "$tmp" >/dev/null; then
		rm -f "$tmp"
		echo "[backup] FAILED: dump did not verify" >&2
		return 1
	fi
	mv "$tmp" "$out"
	chmod 600 "$out"
	echo "[backup] ok $out ($(du -h "$out" | cut -f1))"
	# Prune only after a verified backup exists.
	find "$DIR" -maxdepth 1 -name 'academy-*.dump' -type f -mtime +"$KEEP" -print -delete
}

seconds_until_next_run() {
	now=$(date -u +%s)
	today=$(date -u +%Y-%m-%d)
	target=$(date -u -d "$today $HOUR:00:00" +%s 2>/dev/null || echo $((now - now % 86400 + HOUR * 3600)))
	if [ "$target" -le "$now" ]; then
		target=$((target + 86400))
	fi
	echo $((target - now))
}

if [ "${1:-}" = "--loop" ]; then
	echo "[backup] scheduler started: daily at ${HOUR}:00 UTC, keeping ${KEEP} days"
	while true; do
		wait_s=$(seconds_until_next_run)
		echo "[backup] next run in ${wait_s}s"
		sleep "$wait_s"
		take_backup || echo "[backup] will retry at the next scheduled time" >&2
	done
else
	take_backup
fi
