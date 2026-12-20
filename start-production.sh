#!/bin/sh
set -eu
: "${VISIONDESK_DATA_DIR:?Set the persistent volume mount path}"
mkdir -p "$VISIONDESK_DATA_DIR/media" "$VISIONDESK_DATA_DIR/model_weights"
python manage.py migrate --noinput
python manage.py collectstatic --noinput
python manage.py download_model
exec gunicorn visiondesk.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 1 --threads 2 --timeout 180 --access-logfile - --error-logfile -
