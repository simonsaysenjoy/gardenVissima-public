#!/usr/bin/env bash
# Compile all .po translation files to .mo binaries.
# Run after editing any .po file: ./compile_translations.sh

set -euo pipefail

for po in locales/*/LC_MESSAGES/messages.po; do
    mo="${po%.po}.mo"
    msgfmt "$po" -o "$mo"
    echo "Done $po"
done