#!/usr/bin/env bash
# Ready-to-run cURL cookbook for Alial API (https://api.alial.group)
# Set your key first: export ALIAL_API_KEY="ak_live_..."
set -euo pipefail

BASE_URL="${ALIAL_API_URL:-https://api.alial.group}"
API_KEY="${ALIAL_API_KEY:?Set ALIAL_API_KEY=ak_live_... first}"

# 1. Health check
curl -sS "${BASE_URL}/health" | jq .

# 2. Check balance & current rate
curl -sS "${BASE_URL}/v1/billing/balance" \
  -H "Authorization: Bearer ${API_KEY}" | jq .

# 3. Recognize a single invoice (sync)
# curl -sS -X POST "${BASE_URL}/v1/invoices" \
#   -H "Authorization: Bearer ${API_KEY}" \
#   -F "file=@invoice.pdf" \
#   -F "our_inns=7802704406" | jq .

# 4. Recognize a batch of up to 50 invoices (async)
# curl -sS -X POST "${BASE_URL}/v1/invoices/batch" \
#   -H "Authorization: Bearer ${API_KEY}" \
#   -F "files=@invoice1.pdf" \
#   -F "files=@invoice2.pdf" \
#   -F "our_inns=7802704406" | jq .

# 5. Universal OCR extract (modes: text | document | table | passport | requisites)
# curl -sS -X POST "${BASE_URL}/v1/ocr/extract" \
#   -H "Authorization: Bearer ${API_KEY}" \
#   -F "file=@scan.jpg" \
#   -F "mode=text" \
#   -F "preprocess=auto" | jq .

# 6. Compare two contract revisions (sync)
# curl -sS -X POST "${BASE_URL}/v1/compare/process" \
#   -H "Authorization: Bearer ${API_KEY}" \
#   -F "file_a=@contract_v1.docx" \
#   -F "file_b=@contract_v2.pdf" | jq .
