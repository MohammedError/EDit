#!/bin/sh
# Restore a backup made by backup.sh. DESTRUCTIVE: replaces the current database contents.
# Use the wrapper, which stops the app first and starts it again afterwards:
#   deploy/pc/academy.cmd restore academy-YYYYMMDD-HHMMSS.dump -Yes
#
# A fresh safety backup is always taken first, so a restore can itself be undone.
set -eu

FILE="${1:-}"
CONFIRM="${2:-}"

if [ -z "$FILE" ] || [ ! -f "$FILE" ]; then
	echo "usage: restore.sh /backups/academy-<stamp>.dump --yes" >&2
	exit 2
fi
if [ "$CONFIRM" != "--yes" ]; then
	echo "This replaces database '$PGDATABASE' with $FILE. Re-run with --yes to confirm." >&2
	exit 2
fi

pg_restore --list "$FILE" >/dev/null || { echo "Backup file did not verify; nothing changed." >&2; exit 1; }

echo "[restore] taking a safety backup of the current database first"
sh /usr/local/bin/backup.sh

echo "[restore] restoring $FILE into $PGDATABASE"
pg_restore --clean --if-exists --no-owner --single-transaction --dbname="$PGDATABASE" "$FILE"
echo "[restore] done. Start the app again and sign in to check."
