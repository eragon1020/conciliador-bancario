#!/usr/bin/env bash
# Script de build para Render (Web Service Python).
set -o errexit
set -o pipefail

pip install --upgrade pip
pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py seed_bancos
