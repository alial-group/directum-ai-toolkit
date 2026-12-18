# TypeScript / Node.js клиент для `api.alial.group`

Клиент без внешних зависимостей ([`alialApiClient.ts`](./alialApiClient.ts)) на нативном `fetch` / `FormData` (Node.js 20+).

```ts
import { AlialApiClient } from './alialApiClient';

const api = new AlialApiClient({
  apiKey: process.env.ALIAL_API_KEY!,
});

const invoice = await api.recognizeInvoice('./schet.pdf', {
  ourInns: ['7802704406'],
});
console.log(invoice.result?.counterparty_name, invoice.needs_review);

const diff = await api.compareDocuments('./v1.docx', './v2.pdf');
console.log(diff);
```
