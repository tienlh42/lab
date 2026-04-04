#!/bin/sh
set -e

echo "Waiting for PostgreSQL..."
python wait_for_db.py

if [ "$RUN_MIGRATE" = "true" ]; then
  python manage.py migrate --noinput
fi

echo "Collecting static files..."
python manage.py collectstatic --noinput

exec "$@"
