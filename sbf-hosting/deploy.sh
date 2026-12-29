#!/usr/bin/env bash
# Publishes sbf-hosting/site on Cloudflare. Stops if the pages do not match tools/site/build.py.
set -euo pipefail
cd "$(dirname "$0")"
python3 ../tools/site/build.py --check
npx wrangler@4 deploy
