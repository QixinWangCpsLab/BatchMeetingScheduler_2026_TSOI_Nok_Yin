#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

# Use a separate project and database for each run.
project="capstone-load-$(openssl rand -hex 8)"
export WEB_PORT=0
export DB_PASSWORD="$(openssl rand -hex 24)"
export MYSQL_ROOT_PASSWORD="$(openssl rand -hex 24)"

load_compose() {
    docker compose -p "$project" --env-file /dev/null \
        -f compose.yaml -f tests/load/compose.yaml "$@"
}

trap 'load_compose down --volumes --rmi local' EXIT
load_compose up --build --wait --wait-timeout 120 web

load_database() {
    load_compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -h127.0.0.1 -u"$MYSQL_USER" -N -B "$MYSQL_DATABASE"'
}

case "${1:-homepage}" in
    homepage)
        load_compose run --rm --no-deps k6 run /scripts/homepage.js
        ;;
    submissions)
        load_database < tests/load/students.sql
        load_compose run --rm --no-deps k6 run /scripts/submissions.js

        # Each student must have exactly one row for each expected rank.
        counts=$(load_database <<'SQL'
SELECT COUNT(*), (SELECT COUNT(*) FROM preference)
FROM (
    SELECT studentid FROM preference
    JOIN studentexammatch USING (examid, studentid)
    WHERE examid = 'load-test'
    GROUP BY studentid
    HAVING COUNT(*) = 2
       AND SUM(priority = 1 AND timeslotid = 1) = 1
       AND SUM(priority = 2 AND timeslotid = 2) = 1
) AS correct_rankings;
SQL
        )
        read -r students rows <<< "$counts"
        echo "Correct rankings: $students/10, preference rows: $rows/20"
        [[ "$students" == 10 && "$rows" == 20 ]]
        ;;
    *)
        echo "Usage: bash tests/load/run.sh [homepage|submissions]" >&2
        exit 1
        ;;
esac
