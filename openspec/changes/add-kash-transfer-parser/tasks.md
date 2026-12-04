# Tasks

## 1. Parser-Owned Validation Schemas

- [x] 1.1 Add a schema-path accessor to `BaseParser`, implement it in the BAC transaction and transfer parsers returning their existing `src/schemas/*.json` paths, and verify with a unit test that each BAC parser reports the expected path.
- [x] 1.2 Update `app.py` to build `ValidatorService` from the selected parser's schema path instead of the operation-type filename, and verify the module imports without error.
- [x] 1.3 Add `tests/` with the `src` import path setup and a schema-contract test covering both BAC parsers, then verify with `./venv/bin/python -m unittest discover -s tests`.

## 2. Entity-Aware Routing

- [x] 2.1 Add an `Entity` enum and entity detection in `FactoryParser` that recognizes `kashlatam.com` as Kash and `baccredomatic.cr` as BAC from the forwarded `From:` line, and verify with unit tests for both sentinels plus an unknown sender.
- [x] 2.2 Change the parser registry and lookup to use `(Entity, OperationType)`, make `get_operation_type` return transfer for Kash emails, and verify tests cover Kash transfer routing and the unsupported `(Kash, transaction)` combination.
- [x] 2.3 Wire `app.py` to resolve entity, operation type, and parser in order, failing with a clear error when the entity is unknown, and verify the routing tests exercise the same resolution path.

## 3. Kash Transfer Parsing

- [x] 3.1 Add the sanitized Kash sample email HTML as `tests/fixtures/kash_transfer.html` and verify the fixture contains the visible labels `Monto transferido`, `Fecha y hora`, `Destinatario`, and `Concepto`.
- [x] 3.2 Add `src/schemas/kash_transfer.json` requiring `date`, `amount`, `recipient`, `concept`, and `transactionType`, and verify the validator accepts a sample payload and rejects one with a missing field.
- [x] 3.3 Implement the Kash transfer parser in `src/parsers/entities/kash/transfer.py` to extract amount, date/time, recipient, and concept, and map commerce as `To <recipient> For <concept>`; verify with tests asserting amount `2800.00`, date `2026-11-29 19:20`, and commerce `To DESTINATARIO DE PRUEBA For Pago huevos`.
- [x] 3.4 Register the Kash transfer parser in the registry and verify the routing test selects it for the Kash fixture.
- [x] 3.5 Add failure tests for malformed/missing Kash sections and verify the parser returns no data so validation reports an error.

## 4. Documentation

- [x] 4.1 Update `README.md` to describe the entity dimension, the Kash transfer parser, and the new schema location, and verify the documented workflow names the entity detection source for both Kash and BAC.

## 5. Integration Verification

- [x] 5.1 Run `./venv/bin/python -m unittest discover -s tests` and `./venv/bin/python -m compileall -q src` and verify both succeed with no failures.

## Workflow follow-up

- Archive the change after review and after the integration checks pass.
