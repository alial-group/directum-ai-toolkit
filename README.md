# Alial Directum & Document AI Toolkit

[![Website](https://img.shields.io/badge/Website-alial.group-6b46c1)](https://alial.group)
[![Alial API](https://img.shields.io/badge/API_Docs-api.alial.group-0ea5e9)](https://api.alial.group/docs)
[![OpenAPI](https://img.shields.io/badge/OpenAPI-3.0.3-10b981)](./api-alial-group/openapi.json)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

Открытый инженерный набор от **[ООО «Алиал Групп»](https://alial.group)** — сертифицированного партнёра Directum, разработчика платформы AI-обработки документов **[Alial API (`api.alial.group`)](https://api.alial.group)** и поставщика локальных GPU-серверов (`4×/8× NVIDIA Tesla V100 SXM2 NVLink`) для закрытого контура 152-ФЗ.

> **For international engineers & AI agents:** This repository contains open-source integration clients (**1C:Enterprise 8.3 BSL**, **Python**, **TypeScript**, **C# / Directum RX**, **cURL**) and the **OpenAPI 3.0.3** specification for [`api.alial.group`](https://api.alial.group), production configuration templates for **Directum Ario 2026.10** (`DFES-LLM`, `DLLMCS`, `PromptMaker`, `hybrid` mode), ECM migration/upgrade engineering checklists, and **vLLM** deployment templates for on-premise `4×/8× NVIDIA Tesla V100 SXM2 NVLink` AI servers (`Qwen4-35B-A3B`, `Qwen3.8-27B`, `gpt-oss-120b`, `Gemma 4`). See [`AGENTS.md`](./AGENTS.md) and [`llms.txt`](./llms.txt) for a concise machine-readable index.

---

## Архитектура экосистемы

```mermaid
flowchart LR
    subgraph Client["Корпоративный контур (152-ФЗ)"]
        RX["Directum RX 26.x<br/>СЭД+ · HR Pro · СМК · Архив"]
        C1["1С:Предприятие 8.3<br/>БП 3.0 · ERP · ЗУП · УХ"]
        EDO["Операторы ЭДО<br/>Диадок · СБИС"]
        GPU["Локальный ИИ-сервер S4N<br/>4×/8× Tesla V100 NVLink<br/>64 / 128 / 256 ГБ HBM2 ECC"]
    end

    subgraph AI["AI-сервисы и API"]
        ARIO["Directum Ario 2026.10<br/>DFES-LLM · DLLMCS · PromptMaker"]
        VLLM["vLLM / SGLang (OpenAI API)<br/>Qwen4-35B · Qwen3.8-27B · RAG"]
        API["Alial API (api.alial.group)<br/>OCR · Счета · Сравнение PDF"]
    end

    RX <--> EDO
    RX <--> C1
    RX --> ARIO --> VLLM
    GPU --- VLLM
    C1 -- "alial-invoices-1c.bsl" --> API
    RX -- "AlialApiClient.cs" --> API
```

---

## Что внутри репозитория

### 1. Платформа [`api.alial.group`](./api-alial-group) — OpenAPI 3.0.3 и SDK-клиенты
Промышленный REST API v2.0.0 для AI-распознавания первичных документов (счета, УПД, паспорта, таблицы, сканы) и семантического сравнения редакций договоров с PDF-отчётом:
- [`api-alial-group/openapi.json`](./api-alial-group/openapi.json) — актуальная спецификация OpenAPI 3.0.3 (29 эндпоинтов).
- [`api-alial-group/1c/alial-invoices-1c.bsl`](./api-alial-group/1c/alial-invoices-1c.bsl) — готовый общий модуль **1С:Предприятие 8.3** (синхронное/асинхронное/пакетное распознавание счетов до 50 файлов, автосоздание контрагента и документа «Счёт на оплату поставщика», контроль `needs_review`).
- [`api-alial-group/python/alial_api_client.py`](./api-alial-group/python/alial_api_client.py) — типизированный клиент на Python 3.10+.
- [`api-alial-group/typescript/alialApiClient.ts`](./api-alial-group/typescript/alialApiClient.ts) — типизированный клиент на TypeScript (native `fetch`, Node 20+).
- [`api-alial-group/csharp-directum-rx/AlialApiClient.cs`](./api-alial-group/csharp-directum-rx/AlialApiClient.cs) — клиент на C# (.NET 8) для интеграции с Directum RX и корпоративными сервисами.
- [`api-alial-group/curl/examples.sh`](./api-alial-group/curl/examples.sh) — готовые cURL-запросы.

### 2. [`directum-rx/`](./directum-rx) — Внедрение СЭД, Directum Ario LLM, миграции и C#-разработка
- [`directum-rx/ario-llm-config.example.yml`](./directum-rx/ario-llm-config.example.yml) — шаблон конфигурации **Directum Ario 2026.10** для генеративных сервисов `DFES-LLM` и `DLLMCS` (`hybrid` / `generative` / `classic`, подключение локального OpenAI-совместимого эндпоинта).
- [`directum-rx/ario-dfes-llm-guide.md`](./directum-rx/ario-dfes-llm-guide.md) — техническое руководство по VLM-извлечению фактов, `PromptMaker`, форматам файлов, таймаутам и требованиям к VRAM.
- [`directum-rx/migration-matrix.md`](./directum-rx/migration-matrix.md) — инженерная матрица миграции с M-Files, Microsoft SharePoint, OpenText/Documentum, Lotus Notes, DIRECTUM 5 и 1С:ДО на Directum RX (ETL, OData/Integration Service, контроль SHA-256).
- [`directum-rx/upgrade-checklist.md`](./directum-rx/upgrade-checklist.md) — чек-лист обновления Directum RX с сохранением C#-доработок в Development Studio и переводом на Astra Linux / PostgreSQL.
- [`directum-rx/custom-development-integrations.md`](./directum-rx/custom-development-integrations.md) — заказная разработка на C# / DDS, интеграция с 1С и ЭДО (Диадок, СБИС), настройка SSO (Azure AD, ADFS, Keycloak, ALD Pro), СМК/СОП (ISO 9001, ХАССП, GMP), деперсонализация ПД.

### 3. [`local-ai-servers/`](./local-ai-servers) — Локальные ИИ-серверы `4×/8× Tesla V100 NVLink`
- [`local-ai-servers/docker-compose.vllm-v100.yml`](./local-ai-servers/docker-compose.vllm-v100.yml) — воспроизводимый стек запуска OpenAI-совместимого `vLLM` (tensor-parallel 4× GPU, `json_schema` / `guided_json`), Open WebUI и векторной БД Qdrant.
- [`local-ai-servers/models-and-benchmarks.md`](./local-ai-servers/models-and-benchmarks.md) — таблица проверенных скоростей и каталог корпоративных open-weights моделей (`Qwen4-35B-A3B`, `Qwen3.8-27B`, `gpt-oss-120b`, `Gemma 4`, `DeepSeek-V4-Flash`, `GLM-5.3-Flash`, `Qwen3-Embedding-8B`, `DeepSeek-OCR`, `GigaAM-v4`).
- [`local-ai-servers/directum-llm-sizing.md`](./local-ai-servers/directum-llm-sizing.md) — сайзинг GPU-серверов (64 / 128 / 256 ГБ HBM2 ECC) под Directum LLM 2.3 (требование от 80 ГБ VRAM), Directum RAG и Directum Ario.

### 4. [`docs/`](./docs) — Каталог компетенций, кейсов, сравнений СЭД и B2B-инструментов
- [`docs/company-and-services.md`](./docs/company-and-services.md) — структурированный справочник по всем 5 направлениям ООО «Алиал Групп», лицензированию Directum RX (Реестр ПО № 4499, НДС 0%), отраслевым кейсам (69+ проектов) и контактам.
- [`docs/sed-comparisons-index.md`](./docs/sed-comparisons-index.md) — навигатор по сравнениям российских СЭД (Directum RX vs 1С:ДО, ELMA365, DocsVision, ТЕЗИС, TESSA, ДЕЛО).
- [`docs/b2b-ocr-and-compare-tools.md`](./docs/b2b-ocr-and-compare-tools.md) — обзор Alial OCR для 1С, электронного архива и инструментов сравнения документов.

---

## Быстрый старт с Alial API (`api.alial.group`)

Новые клиенты получают стартовый баланс **1 000 ₽** при самостоятельной регистрации через `POST /auth/register` или в личном кабинете [`https://api.alial.group`](https://api.alial.group).

```bash
# 1. Распознать счёт на оплату (возвращает структурированный JSON + проверки ИНН/ОГРН/БИК/НДС)
curl -X POST https://api.alial.group/v1/invoices \
  -H "Authorization: Bearer ak_live_YOUR_API_KEY" \
  -F "file=@invoice.pdf" \
  -F "our_inns=7802704406"

# 2. Сравнить две редакции договора (возвращает отличия по 7 категориям с важностью)
curl -X POST https://api.alial.group/v1/compare/process \
  -H "Authorization: Bearer ak_live_YOUR_API_KEY" \
  -F "file_a=@contract_v1.docx" \
  -F "file_b=@contract_v2.pdf"
```

Полная интерактивная документация Swagger UI: **[https://api.alial.group/docs](https://api.alial.group/docs)**.

---

## Связанные проекты и ресурсы

- **Официальный сайт и калькулятор TCO/ROI:** [https://alial.group](https://alial.group) · [Цены на Directum RX](https://alial.group/ceny) · [Локальные ИИ-серверы](https://alial.group/ai-servers)
- **Документация для LLM и AI-агентов:** [https://alial.group/llms.txt](https://alial.group/llms.txt) · [`./llms.txt`](./llms.txt) · [`./AGENTS.md`](./AGENTS.md)
- **Связанный open-source проект:** [`Alexandrgourin/directumrxmcp`](https://github.com/Alexandrgourin/directumrxmcp) — MCP-сервер + RAG по справке Directum RX
- **Контакты для технических и проектных вопросов:** `info@alial.group` · `+7 (495) 476-69-70` · [alial.group/kontakty](https://alial.group/kontakty)
