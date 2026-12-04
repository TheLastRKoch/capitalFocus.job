# Design

## Context

See proposal.md for motivation. Today `TransactionParser.parse(...)` calls `HtmlUtils.extract_content_from_html(..., tag_query='td')`, which concatenates every `<td>` text with a `$%` suffix, then applies one regex (`r'(?:([A-z ]+))(?:\:\$\%|\$\%)(.+?)\$\%'`) to recover key/value pairs. `TextUtils.normalize_text` strips accents (NFD + remove `Mn`), `DateUtils` converts BAC source dates to `TARGET_FORMAT` (`%Y-%m-%d %H:%M`), and `ValidatorService` checks the result against `src/schemas/transaction.json`. The mapper (`TransactionParser.get_mapper_schema()`) maps keys to a canonical transaction shape.

## Goals / Non-Goals

**Goals:**
- Replace the `$%` flattening + monolithic regex with DOM/CSS-selector row extraction.
- Make label normalization, value extraction, date/amount parsing, and card detection explicit and unit-testable.
- Keep the public contract (`parse(...)` output keys) aligned with `get_mapper_schema()` and `src/schemas/transaction.json`.

**Non-Goals:**
- No change to `TransferParser`, `GmailService`, or `TeableService` / `TransactionsRepository`.
- No change to the canonical mapper keys or the transaction JSON schema.

## Decisions

### 1. Row extraction via direct `<td>` children

Add a helper to `HtmlUtils` (e.g. `extract_key_value_rows(html: str) -> list[tuple[str, str]]`) that parses HTML with BeautifulSoup and, for each `<tr>`, collects cells via `tr.find_all('td', recursive=False)`. Rows with exactly two direct `<td>` cells yield a `(label, value)` pair; all other rows (spacer cells, banners, headers, footers) are skipped.

- **Rationale:** `recursive=False` restricts to direct cells, so nested tables/banners cannot masquerade as data rows. This also works through `<blockquote>`/forwarding wrappers because BeautifulSoup traverses the whole document tree regardless of nesting.
- **Alternative considered:** Keep the flat `<td>` scan and add a more precise regex. Rejected: it preserves the delimiter dependency and broad character classes the issue asks to remove.

### 2. Label detection and normalization

A first cell is a label only when `cell.get_text(strip=True)` ends with `:`. Normalize by stripping the trailing colon, running `TextUtils.normalize_text` (accent removal), and collapsing whitespace with `" ".join(...split())`.

- **Rationale:** Colon termination is the reliable discriminator between a real field label and layout text; reusing `TextUtils` keeps accent handling consistent with the rest of the codebase.
- **Alternative considered:** A fixed allowlist of known labels. Rejected: it silently drops unknown-but-valid future fields.

### 3. Value extraction

The second cell's text is extracted with `get_text(" ", strip=True)` so internal whitespace collapses and the leading/trailing whitespace is removed.

- **Rationale:** Produces clean raw values before field-specific parsing.

### 4. Field-specific parsing with loud failures

In `TransactionParser`, iterate the extracted rows and dispatch on the normalized key:

- `Fecha`: reuse `DateUtils.replace_month_key_with_number` + `DateUtils.formatter` with `DATE_SOURCE_FORMAT` → `TARGET_FORMAT`; wrap in a `try/except` that raises a clear, field-specific error on `ValueError`.
- `Monto`: split the currency code (first 3 characters) from the amount; strip thousands separators and convert with `float`, raising a clear error when the amount cannot be parsed.
- `VISA`/`MASTER`/`AMEX` (as label, or detected within the value): strip `*` and store the result under `Tarjeta`.
- `Tarjeta` (or any other label): strip `*` from masked card values and otherwise store the raw value under the normalized key.

- **Rationale:** Keeps the existing output contract (`Moneda`, `Monto`, `Tarjeta`, `Fecha`, raw keys) while replacing the regex dispatch with an explicit `match`/dict dispatch.
- **Alternative considered:** Centralizing all value parsing in `JsonMapperService`. Rejected: value parsing is parser-domain logic, and the mapper already has a stable contract.

### 5. Test strategy

Add unit tests under `tests/` using sanitized HTML fixtures (direct transaction, forwarded `FARMACIA AM PM PASEO M` sample, different card brands, malformed date/amount, missing fields). Tests exercise `TransactionParser.parse(...)` directly and require no network, Gmail, or Teable credentials.

- **Rationale:** Fixtures make behavior deterministic and CI-safe.

## Risks / Trade-offs

- [A row changes structure (extra `<td>`, colspan cells) in a future BAC template] → Mitigation: rows without exactly two direct `<td>` cells are ignored; add a fixture when a new template appears.
- [Card network detection in the value could misfire if a commerce name contains "VISA"] → Mitigation: only match the network tokens when the row is the card/tarjeta row or the value begins with a known network token.
- [Month-name date parsing already looks fragile (`replace_month_key_with_number` takes the first 3 characters)] → Mitigation: keep the existing flow but make failures loud; do not broaden scope to a full date rewrite.
- [Regressing `TransferParser` behavior] → Mitigation: `TransferParser` is out of scope and untouched; existing parser-routing tests continue to pass.

## Migration Plan

No data or schema migration. Deploy as a normal code change to `dev`; rollback is `git revert` of the parser/helper change, since the output contract is unchanged.

## Open Questions

- **Cross-repo ownership:** Issue #127 was filed in `TheLastRKoch/capitalFocus.service` but references modules that only exist in this repository (`capitalFocus.job`). This change is implemented here; confirm the owning project/repo is correct before archive.
- **Moneda vs. schema:** `Moneda` is produced by the parser but is not a property of `src/schemas/transaction.json` (only `Monto` is). Confirm whether `Moneda` should also be added to the schema or dropped.
