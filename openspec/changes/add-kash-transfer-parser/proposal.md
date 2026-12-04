# Proposal

## Why

The job currently recognizes only BAC emails, and its factory selects a parser using the operation type alone (`TRANSACTION` or `TRANSFER`). A Kash transfer notification also says "transferencia", so it would be sent to the BAC transfer parser and fail or produce wrong data. Supporting Kash requires both a new parser and an entity dimension in parser selection.

## What Changes

- Add a Kash entity under `src/parsers/entities/kash/` with a transfer parser that extracts the transferred amount, the transfer date/time, and the commerce description from Kash transfer emails.
- Add entity detection based on the forwarded `From:` line present in the email body:
  - Kash: `no-reply@kashlatam.com`
  - BAC: `Notificación BAC <NotificacionBAC@baccredomatic.cr>`
- Make parser selection entity-aware: parsers are resolved by the pair (entity, operation type) instead of operation type alone.
- Let each parser own its validation schema path so Kash can validate against its own schema while BAC keeps its current schemas.
- Add a Kash transfer JSON schema for the extracted payload.
- Preserve existing BAC transaction and transfer behavior.

## Capabilities

### New Capabilities

- `parser-routing`: Detects the email entity from the forwarded sender line, determines the operation type, and selects the matching parser for the entity/operation pair.
- `kash-transfers`: Extracts and normalizes amount, date/time, and commerce from Kash transfer notification emails.

### Modified Capabilities

<!-- No existing specs exist yet; BAC behavior is preserved as described in Impact. -->

## Impact

- `src/parsers/factory.py`: add entity detection and entity-aware parser resolution.
- `src/parsers/entities/kash/transfer.py`: new Kash transfer parser.
- `src/parsers/base.py`: expose the parser's schema path (or equivalent contract) used by validation.
- `src/app.py`: use the parser-provided schema path instead of deriving it from the operation type.
- `src/schemas/`: add the Kash transfer schema; existing `transaction.json` and `transfer.json` remain in use for BAC.
- No new runtime dependencies; parsing continues to use BeautifulSoup, `re`, and existing utilities.
