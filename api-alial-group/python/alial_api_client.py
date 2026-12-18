"""Minimal typed Python 3.10+ client for Alial API (https://api.alial.group).

Zero mandatory third-party dependencies beyond `requests` (standard `pip install requests`).
Supports:
- Invoice recognition (sync, async polling, batch up to 50 files)
- Universal OCR (`/v1/ocr/extract` and `/v1/ocr/jobs`)
- Document / contract comparison (`/v1/compare/process`, `/v1/compare/jobs`, `report.pdf`)
- Account balance & health checks

Docs: https://api.alial.group/docs
Site: https://alial.group
"""

from __future__ import annotations

import base64
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import requests

OcrMode = Literal["text", "document", "table", "passport", "requisites"]
PreprocessMode = Literal["auto", "rotate_only", "none"]


class AlialApiError(RuntimeError):
    """Raised when api.alial.group returns a non-2xx status code or failed job."""

    def __init__(self, status_code: int, message: str, payload: Any = None) -> None:
        super().__init__(f"Alial API error ({status_code}): {message}")
        self.status_code = status_code
        self.payload = payload


@dataclass
class AlialApiClient:
    """Synchronous HTTP client for https://api.alial.group v2.0.0."""

    api_key: str
    base_url: str = "https://api.alial.group"
    timeout_sec: float = 180.0

    def __post_init__(self) -> None:
        self.base_url = self.base_url.rstrip("/")
        self._session = requests.Session()
        self._session.headers.update({"Authorization": f"Bearer {self.api_key}"})

    def _request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        kwargs.setdefault("timeout", self.timeout_sec)
        response = self._session.request(method, f"{self.base_url}{path}", **kwargs)
        if not response.ok:
            try:
                payload = response.json()
                err = payload.get("error") or {}
                message = err.get("message") if isinstance(err, dict) else str(payload)
            except ValueError:
                payload = response.text
                message = response.text[:300]
            raise AlialApiError(response.status_code, message or response.reason, payload)
        return response

    # ------------------------------------------------------------------
    # System & Billing
    # ------------------------------------------------------------------
    def health(self) -> dict[str, Any]:
        return self._request("GET", "/health").json()

    def get_balance(self) -> dict[str, Any]:
        return self._request("GET", "/v1/billing/balance").json()

    # ------------------------------------------------------------------
    # Invoices (/v1/invoices)
    # ------------------------------------------------------------------
    def recognize_invoice(
        self,
        file_path: str | Path,
        *,
        our_inns: str | list[str] | None = None,
        async_mode: bool = False,
    ) -> dict[str, Any]:
        """Recognize a single payment invoice (PDF, image, DOCX/DOC/RTF/ODT)."""
        path = Path(file_path)
        data: dict[str, str] = {}
        if our_inns:
            data["our_inns"] = ",".join(our_inns) if isinstance(our_inns, list) else our_inns
        if async_mode:
            data["async"] = "true"

        with path.open("rb") as fh:
            files = {"file": (path.name, fh)}
            return self._request("POST", "/v1/invoices", files=files, data=data).json()

    def get_invoice(self, request_id: str) -> dict[str, Any]:
        return self._request("GET", f"/v1/invoices/{request_id}").json()

    def wait_invoice(
        self,
        request_id: str,
        *,
        poll_interval_sec: float = 2.0,
        max_wait_sec: float = 180.0,
    ) -> dict[str, Any]:
        deadline = time.monotonic() + max_wait_sec
        while True:
            payload = self.get_invoice(request_id)
            status = payload.get("status")
            if status == "completed":
                return payload
            if status == "failed":
                err = payload.get("error") or {}
                raise AlialApiError(500, err.get("message", "Invoice job failed"), payload)
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Invoice {request_id} did not finish within {max_wait_sec}s")
            time.sleep(poll_interval_sec)

    def recognize_invoices_batch(
        self,
        file_paths: list[str | Path],
        *,
        our_inns: str | list[str] | None = None,
    ) -> dict[str, Any]:
        """Submit up to 50 invoices in a single batch (`POST /v1/invoices/batch`)."""
        if not 1 <= len(file_paths) <= 50:
            raise ValueError("Batch size must be between 1 and 50 files.")

        encoded_files = []
        for item in file_paths:
            path = Path(item)
            encoded_files.append(
                {
                    "file_name": path.name,
                    "file_base64": base64.b64encode(path.read_bytes()).decode("ascii"),
                }
            )
        body: dict[str, Any] = {"files": encoded_files}
        if our_inns:
            body["our_inns"] = our_inns
        return self._request("POST", "/v1/invoices/batch", json=body).json()

    def get_invoice_batch(self, batch_id: str, *, include_results: bool = True) -> dict[str, Any]:
        params = {"results": "true" if include_results else "false"}
        return self._request("GET", f"/v1/invoices/batch/{batch_id}", params=params).json()

    # ------------------------------------------------------------------
    # Universal OCR (/v1/ocr/extract & /v1/ocr/jobs)
    # ------------------------------------------------------------------
    def ocr_extract(
        self,
        file_path: str | Path,
        *,
        mode: OcrMode = "text",
        preprocess: PreprocessMode = "auto",
        words: bool = False,
    ) -> dict[str, Any]:
        """Synchronous OCR extraction (PaddleOCR PP-OCRv5 + LLM post-correction)."""
        path = Path(file_path)
        data = {
            "mode": mode,
            "preprocess": preprocess,
            "words": "true" if words else "false",
        }
        with path.open("rb") as fh:
            files = {"file": (path.name, fh)}
            return self._request("POST", "/v1/ocr/extract", files=files, data=data).json()

    def ocr_run_job(
        self,
        file_path: str | Path,
        *,
        mode: OcrMode = "text",
        preprocess: PreprocessMode = "auto",
        poll_interval_sec: float = 2.0,
        max_wait_sec: float = 300.0,
    ) -> dict[str, Any]:
        """Run asynchronous OCR job (`/v1/ocr/jobs`) and wait for the final result."""
        path = Path(file_path)
        with path.open("rb") as fh:
            job = self._request(
                "POST",
                "/v1/ocr/jobs",
                files={"file": (path.name, fh)},
                data={"mode": mode, "preprocess": preprocess},
            ).json()

        job_id = job["job_id"]
        deadline = time.monotonic() + max_wait_sec
        while True:
            state = self._request("GET", f"/v1/ocr/jobs/{job_id}").json()
            stage = state.get("stage")
            if stage == "done":
                return self._request("GET", f"/v1/ocr/jobs/{job_id}/result").json()
            if stage == "failed":
                raise AlialApiError(500, str(state.get("error", "OCR job failed")), state)
            if time.monotonic() >= deadline:
                raise TimeoutError(f"OCR job {job_id} timed out after {max_wait_sec}s")
            time.sleep(poll_interval_sec)

    # ------------------------------------------------------------------
    # Contract & Document Comparison (/v1/compare/*)
    # ------------------------------------------------------------------
    def compare_documents(
        self,
        file_a: str | Path,
        file_b: str | Path,
        *,
        ignore_case: bool = False,
        ignore_punct: bool = False,
    ) -> dict[str, Any]:
        """Synchronous comparison of two document revisions across 7 categories."""
        path_a, path_b = Path(file_a), Path(file_b)
        data = {
            "ignore_case": "true" if ignore_case else "false",
            "ignore_punct": "true" if ignore_punct else "false",
        }
        with path_a.open("rb") as fa, path_b.open("rb") as fb:
            files = {
                "file_a": (path_a.name, fa),
                "file_b": (path_b.name, fb),
            }
            return self._request("POST", "/v1/compare/process", files=files, data=data).json()

    def compare_job_with_pdf(
        self,
        file_a: str | Path,
        file_b: str | Path,
        pdf_output_path: str | Path,
        *,
        poll_interval_sec: float = 2.0,
        max_wait_sec: float = 300.0,
    ) -> dict[str, Any]:
        """Run async compare job, fetch full diff result, and save highlighted PDF report."""
        path_a, path_b = Path(file_a), Path(file_b)
        with path_a.open("rb") as fa, path_b.open("rb") as fb:
            job = self._request(
                "POST",
                "/v1/compare/jobs",
                files={"file_a": (path_a.name, fa), "file_b": (path_b.name, fb)},
            ).json()

        job_id = job["job_id"]
        deadline = time.monotonic() + max_wait_sec
        while True:
            state = self._request("GET", f"/v1/compare/jobs/{job_id}").json()
            stage = state.get("stage")
            if stage == "done":
                result = self._request("GET", f"/v1/compare/jobs/{job_id}/result").json()
                pdf_res = self._request("POST", f"/v1/compare/jobs/{job_id}/report.pdf")
                Path(pdf_output_path).write_bytes(pdf_res.content)
                return result
            if stage == "failed":
                raise AlialApiError(500, str(state.get("error", "Compare job failed")), state)
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Compare job {job_id} timed out after {max_wait_sec}s")
            time.sleep(poll_interval_sec)


if __name__ == "__main__":
    import os

    key = os.environ.get("ALIAL_API_KEY", "")
    if not key:
        print("Set ALIAL_API_KEY=ak_live_... to test against https://api.alial.group")
    else:
        client = AlialApiClient(api_key=key)
        print("Health:", client.health())
        print("Balance:", client.get_balance())
