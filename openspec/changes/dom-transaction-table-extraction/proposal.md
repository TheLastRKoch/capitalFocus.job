# Proposal

## Why

`TransactionParser` (BAC transaction emails) currently flattens every `<td>` into a `$%`-delimited string and relies on a monolithic regular expression to recover key/value pairs. This is fragile: it depends on a synthetic delimiter, uses a broad character class (`[A-z ]`) that drops accented labels, mis-normalizes keys, and fails silently on malformed dates and amounts. Migrating to DOM/CSS-selector extraction over the email's key-value table rows makes the parser explicit, robust, and unit-testable without live Gmail or Teable credentials.

## What Changes

- Replace `$%`-delimited text flattening and the monolithic `_BAC_TRANSACTION_PATTERN` regex with DOM/CSS-selector extraction over `<tr>` rows containing two direct `<td>` cells (`recursive=False`).
- Introduce explicit field-label normalization: a first `<td>` is treated as a field label only when its trimmed text ends with a colon (`:`), with the trailing colon, accents, and extra whitespace stripped so keys align with the mapper schema and `src/schemas/transaction.json`.
- Extract the second `<td>` text (collapsed internal whitespace) as the raw field value, consistently across direct and forwarded (blockquote-wrapped) emails.
- Keep field-level value parsing explicit: `Fecha` → `TARGET_FORMAT` via `DateUtils` (raising a clear error on unparseable dates); `Monto` → currency code + numeric amount (thousands/decimal handling, clear error on malformed amounts); card network detection (`VISA`, `MASTER`, `AMEX`) whether the network appears as label or value, with mask characters (`*`) stripped from the masked card identifier.
- Preserve all remaining fields without custom `$%` delimiters or broad regex character classes.
- Add unit tests using sanitized HTML fixtures (forwarded `FARMACIA AM PM PASEO M` sample, direct transaction emails, different card brands, malformed/missing fields) that run in CI with zero external network calls.

## Capabilities

### New Capabilities
- `bac-transaction-parsing`: Parsing BAC credit/debit card transaction notification emails into structured, schema-aligned transaction data via DOM-based key-value table extraction.

### Modified Capabilities
<!-- None: this is the first spec for this repository's parser capability. -->

## Impact

- **Code:** `src/parsers/entities/bac/transaction.py`, `src/utils/html.py` (shared HTML row/text helpers), and new unit tests under `tests/`.
- **Contracts:** `TransactionParser.parse(...)` output keys must align with `TransactionParser.get_mapper_schema()` and `src/schemas/transaction.json`.
- **Out of scope:** `TransferParser` (`src/parsers/entities/bac/transfer.py`), `GmailService` MIME/forwarding changes, and `TeableService` / `TransactionsRepository` API behavior.
- **Cross-repo note (open question):** This issue (#127) was filed in `TheLastRKoch/capitalFocus.service`, but every module it references (`src/parsers/entities/bac/transaction.py`, `src/utils/html.py`, `GmailService`, `TeableService`) lives in this repository (`TheLastRKoch/capitalFocus.job`). Per decision, this spec is authored here in `capitalFocus.job`, where the implementation will occur. The `capitalFocus.service` issue is referenced from the PR body using its fully-qualified form.
