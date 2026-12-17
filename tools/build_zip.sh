#!/bin/zsh
# Собирает dist/smysl.zip для загрузки в claude.ai и Claude Desktop.
# В архиве папка smysl/ с SKILL.md внутри.
set -e
cd "$(dirname "$0")/.."
mkdir -p dist
rm -f dist/smysl.zip
(cd skills && zip -qr ../dist/smysl.zip smysl -x '*.DS_Store' -x '*__pycache__*' -x '*.pyc')
echo "Готово: dist/smysl.zip"
unzip -l dist/smysl.zip | tail -n +4 | sed '$d' | sed '$d'
