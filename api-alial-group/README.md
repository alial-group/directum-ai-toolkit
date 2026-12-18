# Alial API (`api.alial.group`) — AI Document Platform

**Базовый URL:** `https://api.alial.group` · **Интерактивная документация (Swagger UI):** [api.alial.group/docs](https://api.alial.group/docs) · **OpenAPI 3.0.3:** [`./openapi.json`](./openapi.json)

**Alial API v2.0.0** — промышленная REST API-платформа от [ООО «Алиал Групп»](https://alial.group) для автоматического распознавания счетов, первичных учётных документов, паспортов, таблиц и семантического сравнения редакций договоров.

---

## Быстрый старт и авторизация

1. **Регистрация:** создайте аккаунт в личном кабинете [api.alial.group](https://api.alial.group) или через `POST /auth/register`. Новые клиенты автоматически получают **стартовый баланс 1 000 ₽** (базовый тариф 10 ₽ за файл; для корпоративных потоков — договорной тариф).
2. **Выпуск API-ключа:** в разделе **API-ключи** (или `POST /v1/keys`) выпустите постоянный ключ формата `ak_live_…`.
3. **Заголовок запроса:** передавайте ключ в `Authorization: Bearer ak_live_…`.

---

## Основные группы эндпоинтов

| Группа | Эндпоинты | Назначение |
| :--- | :--- | :--- |
| **Счета на оплату** | `POST /v1/invoices`, `GET /v1/invoices/{request_id}`, `POST /v1/invoices/batch`, `GET /v1/invoices/batch/{batch_id}`, `GET /v1/invoices/stats` | Извлечение всех реквизитов счёта (`seller`, `buyer`, `counterparty_*`, `items[]`, суммы, НДС 22/20/10/5/без НДС, сумма прописью) с автоматической математической проверкой контрольных чисел ИНН/ОГРН, ключа р/с по БИК и сумм позиций (`checks[]`, `needs_review`). Пакетная загрузка до **50 файлов** за один запрос. |
| **Универсальный OCR** | `POST /v1/ocr/extract`, `POST /v1/ocr/jobs`, `GET /v1/ocr/jobs/{job_id}`, `GET /v1/ocr/jobs/{job_id}/result`, `GET /v1/ocr/jobs/{job_id}/pages/{n}.webp` | Единый маршрут для всех типов распознавания (`mode`: `text`, `document`, `table`, `passport`, `requisites`). Автоподготовка сканов (поворот 0/90/180/270°, выпрямление перекоса ±5°, контраст) → **PaddleOCR (PP-OCRv5, кириллица)** → языковая коррекция с привязкой `bbox` координат. |
| **Классификация и реквизиты (async / webhook)** | `POST /v1/ocr/process`, `GET /v1/ocr/process/{request_id}` | Автоопределение типа документа (счёт, договор, акт и др.) и извлечение реквизитов с поддержкой `business_units` (определение «нашей» стороны), опроса и HTTPS `webhook_url`. |
| **Сравнение договоров и документов** | `POST /v1/compare/process`, `POST /v1/compare/jobs`, `GET /v1/compare/jobs/{id}`, `GET /v1/compare/jobs/{id}/result`, `POST /v1/compare/jobs/{id}/report.pdf` | Детерминированное сравнение слов + AI-группировка отличий по **7 категориям** (РЕКВИЗИТЫ, УСЛОВИЯ, СУММЫ И ЦЕНЫ, ТАБЛИЧНАЯ ЧАСТЬ, ПОДПИСАНТЫ, СТРУКТУРА, ПРОЧЕЕ), выгрузка визуального **PDF-отчёта с подсветкой** и картинок страниц. |
| **Биллинг и управление** | `GET /v1/billing/balance`, `GET /v1/billing/transactions`, `GET/POST/DELETE /v1/keys`, `GET/PATCH /v1/profile`, `GET /health` | Контроль баланса, история списаний с привязкой к `request_id`, управление ключами и списком `business_units`. |

---

## Лимиты и поддерживаемые форматы

- **Форматы файлов:** `PDF`, `JPG/JPEG`, `PNG`, `TIFF`, `BMP`, `WEBP`, `HEIC`, `DOCX`, `DOC`, `RTF`, `ODT`, `XLSX`, `ODS`, `CSV`, `TXT`, `HTML`, `XML` (зависит от конкретного маршрута — см. [`openapi.json`](./openapi.json)).
- **Базовые лимиты API:** файл до **10 МБ**, до **30 страниц** (из них до 15 страниц скана для `/v1/ocr/extract` и `/v1/compare/*`). При ошибке `4xx/5xx` списание с баланса **не производится**.
- **Хранение данных:** результаты задач OCR/сравнения удаляются автоматически через **60 минут** (или мгновенно через `DELETE`), результаты `/v1/invoices` и `/v1/ocr/process` — через **24 часа**.
- **Закрытый контур (On-Premise 152-ФЗ):** при необходимости развёртывания распознавания и сравнения целиком внутри вашей сети поставляем локальный контур вместе с ИИ-сервером — см. [alial.group/ai-servers](https://alial.group/ai-servers).

---

## Готовые клиенты в этой папке

- **[`./1c/`](./1c)** — готовый общий модуль **1С:Предприятие 8.3** (`alial-invoices-1c.bsl`) для БП 3.0 / ERP / УХ.
- **[`./python/`](./python)** — типизированный Python 3.10+ клиент (`alial_api_client.py`).
- **[`./typescript/`](./typescript)** — типизированный TypeScript / Node 20+ клиент (`alialApiClient.ts`).
- **[`./csharp-directum-rx/`](./csharp-directum-rx)** — C# (.NET 8) клиент для интеграции в Directum RX (`AlialApiClient.cs`).
- **[`./curl/examples.sh`](./curl/examples.sh)** — готовые cURL-примеры.

Подробнее о внедрении OCR в 1С за 1–2 недели: [alial.group/raspoznavanie-schetov-1c](https://alial.group/raspoznavanie-schetov-1c) · Онлайн-сравнение договоров: [alial.group/sravnenie-dogovorov](https://alial.group/sravnenie-dogovorov).
