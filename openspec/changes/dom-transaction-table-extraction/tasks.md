# Tasks

## 1. HTML Key-Value Row Extraction

- [ ] 1.1 Add `HtmlUtils.extract_key_value_rows(html)` returning `(label, value)` pairs from `<tr>` rows with exactly two direct `<td>` cells (`recursive=False`); verify a direct-transaction HTML fixture yields the expected rows
- [ ] 1.2 Confirm forwarded emails (blockquote-wrapped) yield identical rows; verify with a forwarded `FARMACIA AM PM PASEO M` fixture

## 2. Label and Value Normalization

- [ ] 2.1 Implement colon-terminated label detection plus normalization (strip trailing colon, accents via `TextUtils`, collapse whitespace); verify `Tipo de Transacción:` normalizes to `Tipo de Transaccion`
- [ ] 2.2 Implement value extraction with collapsed internal whitespace; verify a value with irregular whitespace collapses to single spaces

## 3. TransactionParser Refactor

- [ ] 3.1 Replace the `$%` regex dispatch in `TransactionParser.parse` with iteration over normalized rows; verify a complete transaction yields `Comercio`, `Ciudad y pais`, `Fecha`, `Tarjeta`, `Autorizacion`, `Referencia`, `Tipo de Transaccion`, `Moneda`, and `Monto`
- [ ] 3.2 Parse `Fecha` via `DateUtils` into `TARGET_FORMAT` and raise a clear error on unparseable dates; verify a malformed-date fixture raises
- [ ] 3.3 Split `Monto` into currency code and numeric amount (thousands separators and decimal points) and raise a clear error on malformed amounts; verify `USD 1,234.56` produces `Moneda` `USD` and `Monto` `1234.56`
- [ ] 3.4 Detect card networks (`VISA`, `MASTER`, `AMEX`) as label or within the value and strip `*` from the masked identifier; verify fixtures for each network and for a network-less masked card

## 4. Tests and Regression Coverage

- [ ] 4.1 Add sanitized HTML fixtures and `unittest` cases (direct, forwarded, card brands, malformed/missing fields) that exercise `TransactionParser.parse` with no network; verify the suite passes via `python -m unittest discover -s tests`
- [ ] 4.2 Confirm `get_mapper_schema()` output keys still align with the parsed keys and `src/schemas/transaction.json`; verify the schema-contract test passes

## 5. Integration Verification

- [ ] 5.1 Run the full test suite and confirm `TransferParser` and parser-routing behavior are unchanged; verify no regressions in existing tests

## Workflow follow-up

- Archive this change after the project's review requirements are satisfied.
- Confirm the cross-repo ownership open question (issue filed in `capitalFocus.service`, code in `capitalFocus.job`) before archiving.
- Resolve whether `Moneda` should be added to `src/schemas/transaction.json` or left as parser-only output.
