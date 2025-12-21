# Invoicing system

This repository contains a production-oriented invoicing subsystem with a mandatory safety split:

- **DEV mode** (`INVOICE_MODE=dev`, default): no real email is sent and no inbox is polled; PDFs are stored locally and full UI is enabled.
- **PROD mode** (`INVOICE_MODE=prod`): SMTP + IMAP logic exists and can be enabled via environment variables, but is never used unless explicitly configured.

## Architecture

**Outgoing invoices**

- Created from existing projects (tasks + time entries + manual rows)
- Status flow: `draft` -> `sent` -> `paid` (or `cancelled`)
- Editing is **versioned**: every save creates a new immutable snapshot and a new PDF version.

**Incoming invoices**

- DEV: upload a PDF or simulate an incoming invoice
- PROD: IMAP polling logic exists (guarded behind `INVOICE_MODE=prod`)
- Status flow: `received` -> `approved` / `rejected` -> `archived`
- Approval supports assigning a **project (optional)** and **account number**; project mappings and defaults are managed in *Economic settings* (`/settings/economy`, admin-only).
- Verification workflow (3-step): team leader -> project manager -> CEO. Workflow state and history are stored separately from the invoice for traceability.

## Incoming invoice workflow (3-step verification)

When an incoming invoice is created (upload/simulate/IMAP ingest), the system creates a workflow row and tries to auto-assign it:

- Detects a project id from PDF text preview / email subject / filename using a configurable regex.
- Assigns the invoice to the configured **team leader** for that project (step 1), then forwards to **project manager** (step 2), then **CEO** (step 3).
- Each step approval creates an audit event in `incoming_invoice_review_event`.

Configure in the app (admin-only): `Settings -> Economic settings` (`/settings/economy`)

- Project id extraction regex
- CEO approver user
- Per-project team leader + project manager mappings

## Storage layout

All PDFs are stored on disk under `invoices/storage/`:

- `outgoing/<id>/current.pdf` (latest)
- `incoming/<id>/current.pdf` (latest)
- `versions/outgoing/<id>/v<version>.pdf` (history)
- `versions/incoming/<id>/v<version>.pdf` (history)

The database stores **relative paths** only; file paths are never exposed in the UI.

## Configuration

Set environment variables (production only):

- `INVOICE_MODE=prod`
- SMTP: `INVOICE_SMTP_HOST`, `INVOICE_SMTP_PORT`, `INVOICE_SMTP_USERNAME`, `INVOICE_SMTP_PASSWORD`, `INVOICE_SMTP_FROM`, `INVOICE_SMTP_STARTTLS`
- IMAP: `INVOICE_IMAP_HOST`, `INVOICE_IMAP_PORT`, `INVOICE_IMAP_USERNAME`, `INVOICE_IMAP_PASSWORD`, `INVOICE_IMAP_MAILBOX`

Optional:

- `INVOICE_STORAGE_ROOT` (defaults to `invoices/storage`)
- `INVOICE_MAX_UPLOAD_BYTES` (defaults to 20MB)
- `PROJECT_ACCOUNT_AUTO_CREATE` (defaults to `1`): auto-create and map a sequential project account when a project is created
- `PROJECT_ACCOUNT_START_AT` (defaults to `5000`): first numeric project account to use for auto-allocation

## Safety notes

The email sender and inbox receiver intentionally raise errors unless `INVOICE_MODE=prod`.
This prevents accidental sending/polling during development and test.
