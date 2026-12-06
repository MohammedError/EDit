#!/bin/sh
# PostgreSQL backups for the EVE'S ARTS awareness platform.
#   backup.sh           take one verified backup now
#   backup.sh --loop    keep backups current (used by the `backup` compose service): one a day at BACKUP_HOUR_UTC,
#                       and a catch-up backup within the hour whenever the newest one is over 25 hours old
#                       (the PC may have been off at the scheduled time).
#
# Every dump (pg_dump custom format, compressed) is verified before older dumps are pruned:
#   1. pg_restore --list reads the whole archive;
#   2. it is restored into a scratch database (<db>_restore_check) on the same server, its tables and
#      migrations are compared with the live database, its rows are counted, and the scratch database is dropped.
# A dump that fails is kept as *.dump.failed for inspection and never replaces a good one.
# The outcome is written to last-backup.txt next to the dumps (shown by `academy.cmd status`).
# Optional: BACKUP_COPY=yes also copies each verified dump to /backups-copy (e.g. a OneDrive for Business folder).
set -eu

DIR="${BACKUP_DIR:-/backups}"
COPY_DIR="${BACKUP_COPY_DIR_IN_CONTAINER:-/backups-copy}"
KEEP="${BACKUP_RETENTION_DAYS:-14}"
HOUR="${BACKUP_HOUR_UTC:-23}"
HOUR="${HOUR#0}"   # "03" -> "3", to compare with the current hour
CHECK_DB="${PGDATABASE}_restore_check"

log() { echo "[backup] $(date -u +%FT%TZ) $*"; }

sql() { psql -X -A -t -q -v ON_ERROR_STOP=1 "$@"; }

# Number of tables, applied migrations and total rows in one database.
table_count() { sql -d "$1" -c "select count(*) from information_schema.tables where table_schema='public' and table_type='BASE TABLE'"; }
migration_count() { sql -d "$1" -c "select count(*) from django_migrations"; }
row_count() {
	sql -d "$1" -c "select coalesce(sum((xpath('/row/c/text()', query_to_xml(format('select count(*) as c from %I.%I', table_schema, table_name), false, true, '')))[1]::text::bigint), 0) from information_schema.tables where table_schema='public' and table_type='BASE TABLE'"
}

drop_check_db() { sql -d postgres -c "DROP DATABASE IF EXISTS \"$CHECK_DB\"" >/dev/null 2>&1 || true; }

# Restore $1 into the scratch database and compare it with the live one. Prints a summary; non-zero on failure.
restore_test() {
	drop_check_db
	sql -d postgres -c "CREATE DATABASE \"$CHECK_DB\"" >/dev/null
	if ! pg_restore --no-owner --exit-on-error --single-transaction --dbname="$CHECK_DB" "$1" 2>/tmp/restore-check.err; then
		echo "restore failed: $(head -c 300 /tmp/restore-check.err | tr '\n' ' ')"
		drop_check_db
		return 1
	fi
	restored_tables=$(table_count "$CHECK_DB"); live_tables=$(table_count "$PGDATABASE")
	restored_migrations=$(migration_count "$CHECK_DB"); live_migrations=$(migration_count "$PGDATABASE")
	restored_rows=$(row_count "$CHECK_DB")
	drop_check_db
	echo "tables=$restored_tables/$live_tables migrations=$restored_migrations/$live_migrations rows=$restored_rows"
	[ "$restored_tables" = "$live_tables" ] && [ "$restored_migrations" = "$live_migrations" ] && [ "$restored_tables" -gt 0 ]
}

write_status() {
	tmp_status="$DIR/.last-backup.txt.partial"
	printf '%s\n' "$@" >"$tmp_status"
	mv "$tmp_status" "$DIR/last-backup.txt"
}

take_backup() {
	mkdir -p "$DIR"
	stamp="$(date -u +%Y%m%d-%H%M%S)"
	tmp="$DIR/.academy-$stamp.dump.partial"
	out="$DIR/academy-$stamp.dump"
	log "dumping $PGDATABASE"
	if ! pg_dump --format=custom --no-owner --file="$tmp"; then
		rm -f "$tmp"
		write_status "status=FAILED" "time=$(date -u +%FT%TZ)" "reason=pg_dump failed"
		log "FAILED: pg_dump" >&2
		return 1
	fi
	if ! pg_restore --list "$tmp" >/dev/null; then
		mv "$tmp" "$out.failed"
		write_status "status=FAILED" "time=$(date -u +%FT%TZ)" "reason=archive did not verify" "file=$(basename "$out").failed"
		log "FAILED: archive did not verify" >&2
		return 1
	fi
	if ! summary=$(restore_test "$tmp"); then
		mv "$tmp" "$out.failed"
		chmod 600 "$out.failed"
		write_status "status=FAILED" "time=$(date -u +%FT%TZ)" "reason=restore test: $summary" "file=$(basename "$out").failed"
		log "FAILED: restore test ($summary)" >&2
		return 1
	fi
	mv "$tmp" "$out"
	chmod 600 "$out"
	size=$(du -h "$out" | cut -f1)
	log "ok $out ($size) restore test: $summary"

	copy="off"
	if [ "${BACKUP_COPY:-}" = "yes" ]; then
		if cp "$out" "$COPY_DIR/" && chmod 600 "$COPY_DIR/$(basename "$out")"; then
			copy="ok"
			find "$COPY_DIR" -maxdepth 1 -name 'academy-*.dump' -type f -mtime +"$KEEP" -delete
		else
			copy="FAILED"
			log "WARNING: copy to the second location failed" >&2
		fi
	fi
	write_status "status=ok" "time=$(date -u +%FT%TZ)" "file=$(basename "$out")" "size=$size" \
		"restore_test=$summary" "copy=$copy"
	# Prune only after a verified backup exists.
	find "$DIR" -maxdepth 1 -name 'academy-*.dump' -type f -mtime +"$KEEP" -print -delete
	find "$DIR" -maxdepth 1 -name 'academy-*.dump.failed' -type f -mtime +"$KEEP" -delete
}

# Newest verified dump younger than $1 minutes?
recent_backup() { [ -n "$(find "$DIR" -maxdepth 1 -name 'academy-*.dump' -type f -mmin -"$1" | head -n 1)" ]; }

if [ "${1:-}" = "--loop" ]; then
	mkdir -p "$DIR"
	log "scheduler started: daily at ${HOUR}:00 UTC (catch-up when the newest backup is over 25 h old), keeping ${KEEP} days"
	while true; do
		now_hour=$(date -u +%H)
		now_hour="${now_hour#0}"
		if ! recent_backup $((25 * 60)); then
			take_backup || log "will retry within the hour" >&2
		elif [ "$now_hour" = "$HOUR" ] && ! recent_backup $((23 * 60)); then
			take_backup || log "will retry within the hour" >&2
		fi
		now=$(date -u +%s)
		sleep $((3600 - now % 3600 + 30))
	done
else
	take_backup
fi
