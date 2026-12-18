/**
 * Zero-dependency TypeScript client (Node 20+ native fetch/FormData/Blob)
 * for Alial API v2.0.0 (https://api.alial.group).
 *
 * OpenAPI docs: https://api.alial.group/docs
 * Website: https://alial.group
 */

import { readFile, writeFile } from 'node:fs/promises';
import { basename } from 'node:path';

export type OcrMode = 'text' | 'document' | 'table' | 'passport' | 'requisites';
export type PreprocessMode = 'auto' | 'rotate_only' | 'none';

export interface AlialClientOptions {
  apiKey: string;
  baseUrl?: string;
  timeoutMs?: number;
}

export interface InvoiceRecognitionResponse {
  request_id: string;
  status: 'queued' | 'processing' | 'completed' | 'failed';
  file_name: string;
  result?: {
    document_type: string;
    number: string | null;
    date: string | null;
    amount_without_vat: number | null;
    vat_amount: number | null;
    amount_with_vat: number | null;
    vat_rate: string | number | null;
    counterparty_name: string | null;
    counterparty_inn: string | null;
    counterparty_kpp: string | null;
    items: Array<{
      name: string;
      quantity: number | null;
      unit: string | null;
      price: number | null;
      amount_with_vat: number | null;
    }>;
    [key: string]: unknown;
  };
  needs_review?: string[];
  processing_time_ms?: number;
  error?: { code: string; message: string };
}

export class AlialApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
    public readonly payload?: unknown,
  ) {
    super(`Alial API error (${status}): ${message}`);
    this.name = 'AlialApiError';
  }
}

export class AlialApiClient {
  private readonly baseUrl: string;
  private readonly apiKey: string;
  private readonly timeoutMs: number;

  constructor(options: AlialClientOptions) {
    this.apiKey = options.apiKey;
    this.baseUrl = (options.baseUrl ?? 'https://api.alial.group').replace(/\/$/, '');
    this.timeoutMs = options.timeoutMs ?? 180_000;
  }

  private async request(path: string, init: RequestInit = {}): Promise<Response> {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeoutMs);

    try {
      const headers = new Headers(init.headers);
      headers.set('Authorization', `Bearer ${this.apiKey}`);
      const res = await fetch(`${this.baseUrl}${path}`, {
        ...init,
        headers,
        signal: controller.signal,
      });

      if (!res.ok) {
        const text = await res.text();
        let payload: unknown = text;
        let message = text.slice(0, 300);
        try {
          const parsed = JSON.parse(text) as { error?: { message?: string } };
          payload = parsed;
          if (parsed.error?.message) message = parsed.error.message;
        } catch {
          // non-JSON error body
        }
        throw new AlialApiError(res.status, message || res.statusText, payload);
      }
      return res;
    } finally {
      clearTimeout(timer);
    }
  }

  async health(): Promise<Record<string, unknown>> {
    return (await this.request('/health')).json() as Promise<Record<string, unknown>>;
  }

  async getBalance(): Promise<{ balance_rub: number; price_per_file: number }> {
    return (await this.request('/v1/billing/balance')).json() as Promise<{
      balance_rub: number;
      price_per_file: number;
    }>;
  }

  async recognizeInvoice(
    filePath: string,
    options?: { ourInns?: string | string[]; async?: boolean },
  ): Promise<InvoiceRecognitionResponse> {
    const buffer = await readFile(filePath);
    const form = new FormData();
    form.append('file', new Blob([buffer]), basename(filePath));
    if (options?.ourInns) {
      form.append(
        'our_inns',
        Array.isArray(options.ourInns) ? options.ourInns.join(',') : options.ourInns,
      );
    }
    if (options?.async) {
      form.append('async', 'true');
    }
    const res = await this.request('/v1/invoices', { method: 'POST', body: form });
    return (await res.json()) as InvoiceRecognitionResponse;
  }

  async ocrExtract(
    filePath: string,
    options?: { mode?: OcrMode; preprocess?: PreprocessMode; words?: boolean },
  ): Promise<Record<string, unknown>> {
    const buffer = await readFile(filePath);
    const form = new FormData();
    form.append('file', new Blob([buffer]), basename(filePath));
    form.append('mode', options?.mode ?? 'text');
    form.append('preprocess', options?.preprocess ?? 'auto');
    if (options?.words) form.append('words', 'true');

    const res = await this.request('/v1/ocr/extract', { method: 'POST', body: form });
    return (await res.json()) as Record<string, unknown>;
  }

  async compareDocuments(
    fileAPath: string,
    fileBPath: string,
    options?: { ignoreCase?: boolean; ignorePunct?: boolean },
  ): Promise<Record<string, unknown>> {
    const [bufA, bufB] = await Promise.all([readFile(fileAPath), readFile(fileBPath)]);
    const form = new FormData();
    form.append('file_a', new Blob([bufA]), basename(fileAPath));
    form.append('file_b', new Blob([bufB]), basename(fileBPath));
    if (options?.ignoreCase) form.append('ignore_case', 'true');
    if (options?.ignorePunct) form.append('ignore_punct', 'true');

    const res = await this.request('/v1/compare/process', { method: 'POST', body: form });
    return (await res.json()) as Record<string, unknown>;
  }

  async downloadCompareReportPdf(jobId: string, outputPath: string): Promise<void> {
    const res = await this.request(`/v1/compare/jobs/${encodeURIComponent(jobId)}/report.pdf`, {
      method: 'POST',
    });
    const pdfBytes = Buffer.from(await res.arrayBuffer());
    await writeFile(outputPath, pdfBytes);
  }
}
