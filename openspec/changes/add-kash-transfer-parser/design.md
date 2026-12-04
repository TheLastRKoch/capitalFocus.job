# Design

## Context

See `proposal.md` for motivation and `specs/` for the behavior contract.

Current parser flow:

- `FactoryParser` stores parsers in a dictionary keyed only by `OperationType` (`TRANSACTION`, `TRANSFER`).
- `FactoryParser.get_operation_type(text)` normalizes text with `TextUtils` and returns `TRANSFER` when it contains "transferencia", otherwise `TRANSACTION` when it contains "transaccion".
- `app.py` derives the validation schema path as `src/schemas/{operation_type.name.lower()}.json`.
- BAC parsers live under `src/parsers/entities/bac/`, return raw field dictionaries, and map them to the service payload through `BaseParser.mapper`.
- `ValidatorService` validates the raw parser output before mapping.

The Kash sample is a forwarded Outlook email. The outer `From` header belongs to the forwarder, while the bank sender appears only in the forwarded `From:` line inside the body. The body is HTML; its visible text contains the labeled sections used for extraction.

## Goals / Non-Goals

**Goals:**

- Select parsers by entity and operation type with a lookup that can grow to more entities.
- Keep BAC routing and validation behavior unchanged.
- Extract Kash amount, date/time, and commerce from the visible text of the email.
- Keep parsing independent of Outlook table layout and image URLs.

**Non-Goals:**

- Supporting Kash operations other than transfers.
- Capturing reference number, payment method, phone number, or currency in the stored payload for this change.
- Replacing the regex-based parsing approach used by the existing parsers.
- Changing the Gmail labels, repository, or service submission contract.

## Decisions

### 1. Detect the entity from the forwarded `From:` line in the body

Add an `Entity` enum (`BAC`, `KASH`) and an entity detection step in `FactoryParser` that normalizes the email text and looks for:

- `kashlatam.com` → `Entity.KASH`
- `baccredomatic.cr` → `Entity.BAC`

Normalization strips accents, so both the Kash `From:` line and `Notificación BAC` are matched case-insensitively.

Alternative considered: use the Gmail `From` header. Rejected because the sample is a forwarded message whose outer sender is the forwarding user; the original bank address only exists inside the body.

Unknown senders return `None`, which the flow reports as an error, consistent with the existing "could not determine operation type" handling.

### 2. Key the parser registry by `(Entity, OperationType)`

Change the registry to a tuple key and `get_parser(entity, operation_type)` to look up `(entity, operation_type)`, raising `ValueError` with both values when absent. `app.py` resolves the entity first, then the operation type, then the parser.

Alternative considered: add composite operation types such as `KASH_TRANSFER`. Rejected because it conflates two independent dimensions and would grow combinatorially as entities or operation types are added.

### 3. Kash emails are always transfers

`get_operation_type` takes the resolved entity and returns `TRANSFER` for `Entity.KASH` without consulting keywords. This avoids the ambiguity introduced by the Kash subject containing "transacción" while the body says "Transferencia".

Alternative considered: rely on the existing keyword order. Rejected because it is fragile: the subject alone would classify as `TRANSACTION` if "transferencia" were absent from the body, and future templates could reorder wording.

### 4. Parsers declare their validation schema

Add a schema-path accessor to `BaseParser`; each parser returns its schema file path. BAC parsers keep `src/schemas/transaction.json` and `src/schemas/transfer.json`; the Kash parser returns `src/schemas/kash_transfer.json`. `app.py` uses the parser accessor instead of building the path from the operation name.

Alternative considered: derive `src/schemas/{entity}_{operation}.json` and rename the BAC schemas. Rejected to avoid unnecessary churn to existing BAC files and behavior.

### 5. Parse the visible text by labeled sections

The Kash parser will:

1. Normalize the HTML, extract visible text with BeautifulSoup, and decode/strip HTML entities.
2. Locate the labeled sections in document order: `Monto transferido`, `N° de referencia:`, `Fecha y hora`, `Destinatario`, `Concepto`, `Método de pago`.
3. Read the value between a label and the next known label:
   - Amount: strip the `₡` symbol and parse the number.
   - Date/time: read `dd/mm/yyyy` plus `hh:mm am|pm`, then format with `DateUtils` to `TARGET_FORMAT` (`%Y-%m-%d %H:%M`).
   - Recipient: first line of the `Destinatario` block (the following phone line is ignored).
   - Concept: the `Concepto` block text.
4. Return raw fields `date`, `amount`, `recipient`, `concept`, and constant `transactionType='TRANSFERENCIA'`.
5. Build `commerce` in the parser's `mapper` override as `To {recipient} For {concept}`, mirroring how the BAC transfer parser composes its commerce field.

Alternative considered: select Outlook `table`/`td` nodes by CSS classes or image filenames. Rejected because the template uses generic nested tables and image URLs that are presentation details; text-order parsing is resilient to style changes.

### 6. Number normalization

Normalize amounts defensively: remove the currency symbol and whitespace, then treat the rightmost `.` or `,` as the decimal separator and remove the other separator. This handles the sample `2800.00` and variants such as `12,500.50` or `12.500,50`.

### 7. Validation schema for Kash

Add `src/schemas/kash_transfer.json` requiring `date` (string), `amount` (number), `recipient` (string), `concept` (string), and `transactionType` (string). Missing sections leave required keys absent, so validation fails and `app.py` reports the existing validation error, matching the spec.

### 8. Verification

Add a stdlib `unittest` suite under `tests/` using a sanitized Kash sample HTML stored as a fixture. Cover: Kash entity detection, BAC entity detection, Kash routing to the transfer parser, and extraction of amount `2800.00`, date `2026-11-29 19:20`, and commerce `To DESTINATARIO DE PRUEBA For Pago huevos`. No new dependency is needed; run with `python -m unittest discover tests`.

## Risks / Trade-offs

- **Template wording changes** → Parsing depends on the visible labels. Mitigation: centralize label strings as parser constants and cover them with the fixture tests.
- **Text-order parsing relies on labels being unique** → If marketing copy repeats a label, the first match is used. Mitigation: anchors are specific (`Monto transferido`, `Fecha y hora`, `Destinatario`, `Concepto`) and the parser can later switch to DOM scoping if needed.
- **Locale-specific number formats** → A number such as `1.234` is ambiguous. Mitigation: the rightmost-separator rule matches the observed format; document the assumption.
- **BAC regression** → Registry key and schema-path changes touch the shared routing path. Mitigation: keep existing BAC parser classes, schema files, and field extraction untouched; add routing tests for BAC.
- **Forwarded body may be absent** → Entity detection fails if Gmail returns only the outer message. Mitigation: start processing errors are already surfaced through `Job/Error`; no silent misrouting occurs.
