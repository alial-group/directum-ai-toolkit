# Python-клиент для `api.alial.group`

Минималистичный типизированный клиент для Python 3.10+ ([`alial_api_client.py`](./alial_api_client.py)), зависимость одна — `requests`.

```bash
pip install requests
export ALIAL_API_KEY="ak_live_..."
```

## Примеры использования

```python
import os
from alial_api_client import AlialApiClient

client = AlialApiClient(api_key=os.environ["ALIAL_API_KEY"])

# 1. Распознать счёт на оплату (с проверкой ИНН/ОГРН/БИК/НДС)
invoice = client.recognize_invoice("schet.pdf", our_inns="7802704406")
print(invoice["result"]["counterparty_name"], invoice["result"]["amount_with_vat"])
print("Требует проверки:", invoice["needs_review"])

# 2. Извлечь таблицу или текст из скана/фото
ocr = client.ocr_extract("scan.jpg", mode="table", preprocess="auto")
print(ocr["tables"])

# 3. Сравнить две версии договора и сохранить PDF-отчёт с подсветкой
diff = client.compare_job_with_pdf("contract_v1.docx", "contract_v2.pdf", "diff-report.pdf")
print("Сходство:", diff["summary"])
```
