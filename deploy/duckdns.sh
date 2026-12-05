#!/bin/sh
# Keeps a DuckDNS name pointing at this server's current public IP (checks every 5 minutes).
# Needs DUCKDNS_SUBDOMAIN (the part before .duckdns.org) and DUCKDNS_TOKEN. The token is never logged.
set -eu

: "${DUCKDNS_SUBDOMAIN:?set DUCKDNS_SUBDOMAIN}"
: "${DUCKDNS_TOKEN:?set DUCKDNS_TOKEN}"
INTERVAL="${DUCKDNS_INTERVAL:-300}"

echo "[duckdns] keeping ${DUCKDNS_SUBDOMAIN}.duckdns.org updated every ${INTERVAL}s"
while true; do
	# Empty ip= lets DuckDNS use the address the request came from (the server's public IP).
	result="$(wget -qO- "https://www.duckdns.org/update?domains=${DUCKDNS_SUBDOMAIN}&token=${DUCKDNS_TOKEN}&ip=" 2>/dev/null || echo ERR)"
	if [ "$result" = "OK" ]; then
		echo "[duckdns] $(date -u +%FT%TZ) OK"
	else
		echo "[duckdns] $(date -u +%FT%TZ) update failed (check subdomain/token)" >&2
	fi
	sleep "$INTERVAL"
done
