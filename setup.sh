#!/usr/bin/env bash
set -e

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

if [ ! -f .env ]; then
    KEY=$(python -c "import secrets; print(secrets.token_urlsafe(50))")
    printf "SECRET_KEY=%s\nDEBUG=True\n" "$KEY" > .env
fi

python manage.py migrate
python manage.py loaddata exercises

echo "Gotowe! Odpal: source .venv/bin/activate && python manage.py runserver"