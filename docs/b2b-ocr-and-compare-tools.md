# Alial OCR и инструменты сравнения документов (B2B и API)

Помимо внедрения Directum RX, **ООО «Алиал Групп»** разрабатывает собственные AI-продукты для работы с первичными документами и договорами на базе единой платформы **[api.alial.group](https://api.alial.group)**.

---

## Корпоративные B2B-решения

| Решение | Что делает | Ссылка |
| :--- | :--- | :--- |
| **Alial OCR: счета в 1С** | Быстрый запуск LLM/OCR-распознавания счетов на оплату в 1С:Бухгалтерия 3.0, 1С:ERP и 1С:УХ за 1–2 недели; математическая проверка ИНН, ОГРН, БИК, р/с и НДС. Готовый BSL-модуль лежит в [`../api-alial-group/1c/alial-invoices-1c.bsl`](../api-alial-group/1c/alial-invoices-1c.bsl). | [alial.group/raspoznavanie-schetov-1c](https://alial.group/raspoznavanie-schetov-1c) |
| **Распознавание первичных документов в 1С** | Извлечение реквизитов и табличных частей из УПД, актов, накладных и многостраничных сканов. | [alial.group/raspoznavanie-dokumentov-1c](https://alial.group/raspoznavanie-dokumentov-1c) · [alial.group/raspoznavanie-pervichnyh-dokumentov](https://alial.group/raspoznavanie-pervichnyh-dokumentov) |
| **Сравнение редакций договоров** | Пословный diff + AI-классификация изменений по 7 юридическим и финансовым категориям, подсветка расхождений и экспорт PDF-отчёта (Word, PDF, сканы, Excel). | [alial.group/sravnenie-dogovorov](https://alial.group/sravnenie-dogovorov) · [alial.group/sravnenie-dokumentov](https://alial.group/sravnenie-dokumentov) |
| **Электронный архив документов** | Юридически значимое хранение первички и договоров по 402-ФЗ и ФСБУ 27/2021. | [alial.group/elektronnyj-arhiv-dokumentov](https://alial.group/elektronnyj-arhiv-dokumentov) |

---

## Каталог онлайн-сервисов на `alial.group`

На портале **[alial.group/servisy](https://alial.group/servisy)** можно бесплатно протестировать движок в браузере без регистрации:
- [Распознавание текста онлайн (фото, сканы, PDF)](https://alial.group/raspoznavanie-teksta)
- [Картинку в Word (DOCX)](https://alial.group/kartinku-v-word) · [PDF в Word с OCR](https://alial.group/pdf-v-word)
- [Таблица из фото в Excel (XLSX)](https://alial.group/tablitsa-iz-foto) · [Распознать паспорт РФ](https://alial.group/raspoznat-pasport)
- [Сравнение документов Word / PDF / Excel](https://alial.group/sravnenie-dokumentov)

Для массовой автоматизации и встраивания в 1С, СЭД, ERP или корпоративные порталы используйте **[Alial API (`https://api.alial.group`)](../api-alial-group/README.md)**.
