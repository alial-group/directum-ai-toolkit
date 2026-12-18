# C# / Directum RX клиент для `api.alial.group`

Файл [`AlialApiClient.cs`](./AlialApiClient.cs) показывает интеграцию с `https://api.alial.group` из C# (.NET 8) — подходит как для изолированной области / внешнего коннектора **Directum RX**, так и для корпоративных .NET-сервисов.

## Сценарии применения в Directum RX

- Автоматическое извлечение реквизитов входящих счетов и первички (`POST /v1/invoices`) с последующим заполнением карточки `IncomingInvoice` и проверкой `needs_review`.
- Сравнение редакций договоров перед согласованием (`POST /v1/compare/process` или `/v1/compare/jobs`) с прикреплением PDF-отчёта отличий к задаче согласования.

Для задач внутри полностью закрытого контура без выхода в интернет используйте локальный ИИ-сервер + **Directum Ario 2026.10** (`DFES-LLM` / `DLLMCS`) — см. [`../../directum-rx/ario-dfes-llm-guide.md`](../../directum-rx/ario-dfes-llm-guide.md) и [alial.group/ai-servers](https://alial.group/ai-servers).
