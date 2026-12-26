# Production replica for checks

A local copy of the published course content only, for screenshots and browser checks. No people, enrolments,
attempts, certificates or any record leave production.

1. `export_replica.py`: run read only inside the web container (`docker exec -i academy-web-1 python manage.py shell <
   export_replica.py`); it prints courses, their drafts, versions, openings and experience rows as JSON after the
   word `REPLICA`.
2. `replica_load.py`: run in `manage.py shell` against a fresh local SQLite database with `REPLICA_JSON` and
   `REPLICA_PASSWORD` set; it creates synthetic users (one Administrator, one author, two employees) and loads the
   content, mapping every user reference to the local Administrator.
3. `experience_gate.py`: with the replica served locally, opens every lesson of the versions the experiences were
   made for in Arabic and English through the author preview, and checks that every configured part mounts with no
   console error.
