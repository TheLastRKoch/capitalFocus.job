# Spec Delta

## Purpose

Defines how BAC credit/debit card transaction notification emails are parsed into structured, schema-aligned transaction data by extracting key-value rows from the email's HTML table.

## ADDED Requirements

### Requirement: Key-Value Table Row Extraction

The system SHALL extract transaction fields from HTML table rows (`<tr>`) that contain exactly two direct `<td>` cells, ignoring spacer cells, banners, headers, and footers.

#### Scenario: Direct transaction email rows are extracted

- **GIVEN** a BAC transaction email whose HTML contains key-value rows with two direct `<td>` cells
- **WHEN** the email is parsed
- **THEN** each such row's first cell is treated as a candidate field label and its second cell as the field value

#### Scenario: Rows without two direct cells are ignored

- **GIVEN** a BAC transaction email whose HTML contains layout wrappers, promotional banners, and footer disclaimers
- **WHEN** the email is parsed
- **THEN** those non-data rows do not produce any transaction fields

#### Scenario: Forwarded emails are still parsed

- **GIVEN** a BAC transaction email body wrapped inside a forwarding container such as `<blockquote type="cite">`
- **WHEN** the email is parsed
- **THEN** key-value rows are extracted identically to a direct email

### Requirement: Field Label Normalization

The system SHALL treat a row's first cell as a field label only when its trimmed text ends with a colon, and SHALL normalize the label by stripping the trailing colon, accents, and extra whitespace.

#### Scenario: Colon-terminated label becomes a key

- **GIVEN** a row whose first cell text is `Fecha:`
- **WHEN** the label is normalized
- **THEN** the key is `Fecha`

#### Scenario: Accented label is normalized

- **GIVEN** a row whose first cell text is `Tipo de Transacción:`
- **WHEN** the label is normalized
- **THEN** the key is `Tipo de Transaccion` with accents removed

#### Scenario: Non-label first cell is not a key

- **GIVEN** a row whose first cell trimmed text does not end with a colon
- **WHEN** the email is parsed
- **THEN** that cell is not treated as a transaction field label

### Requirement: Field Value Extraction

The system SHALL extract the second `<td>` cell's text, with internal whitespace collapsed, as the raw field value.

#### Scenario: Value is extracted and normalized

- **GIVEN** a row whose second cell text contains irregular internal whitespace
- **WHEN** the email is parsed
- **THEN** the raw field value equals the second cell text with internal whitespace collapsed to single spaces

### Requirement: Date Normalization

The system SHALL parse the `Fecha` value into the configured target date-time format and SHALL raise a clear, contextual error when the date string cannot be parsed.

#### Scenario: Valid date is reformatted

- **GIVEN** a transaction whose `Fecha` value matches the BAC source date format
- **WHEN** the email is parsed
- **THEN** the output `Fecha` matches the target date-time format

#### Scenario: Malformed date fails loudly

- **GIVEN** a transaction whose `Fecha` value cannot be parsed
- **WHEN** the email is parsed
- **THEN** a clear, contextual error is raised instead of silently truncating or mismatching the value

### Requirement: Amount and Currency Extraction

The system SHALL split the `Monto` value into a currency code and a numeric amount, handling thousands separators and decimal points, and SHALL raise a clear error on malformed amounts.

#### Scenario: Valid amount is split

- **GIVEN** a transaction whose `Monto` value is `USD 1,234.56`
- **WHEN** the email is parsed
- **THEN** the output `Moneda` is `USD` and the output `Monto` is the numeric value `1234.56`

#### Scenario: Malformed amount fails loudly

- **GIVEN** a transaction whose `Monto` value cannot be split into a currency and a numeric amount
- **WHEN** the email is parsed
- **THEN** a clear, contextual error is raised

### Requirement: Card Network Detection and Mask Stripping

The system SHALL detect card network labels (`VISA`, `MASTER`, `AMEX`) whether they appear as the field label or within the value, and SHALL strip mask characters (`*`) when extracting the masked card identifier into `Tarjeta`.

#### Scenario: Network appears as the label

- **GIVEN** a row whose label is `VISA` and whose value contains a masked card identifier
- **WHEN** the email is parsed
- **THEN** the output `Tarjeta` contains the card identifier with mask characters removed

#### Scenario: Network appears within the value

- **GIVEN** a row whose label is not a card network and whose value contains `VISA` followed by a masked card identifier
- **WHEN** the email is parsed
- **THEN** the card network is detected and the output `Tarjeta` contains the card identifier with mask characters removed

#### Scenario: Card identifier without a network label

- **GIVEN** a row whose label is `Tarjeta` and whose value is a masked card identifier with no network label
- **WHEN** the email is parsed
- **THEN** the output `Tarjeta` contains the card identifier with mask characters removed

### Requirement: Schema and Mapper Alignment

The system SHALL produce output keys that align with the transaction mapper schema and `src/schemas/transaction.json`, handling optional or missing fields explicitly rather than silently dropping or misnaming them.

#### Scenario: Complete transaction yields all expected fields

- **GIVEN** a complete BAC transaction email, direct or forwarded
- **WHEN** the email is parsed
- **THEN** the output contains `Comercio`, `Ciudad y pais`, `Fecha`, `Tarjeta`, `Autorizacion`, `Referencia`, `Tipo de Transaccion`, `Moneda`, and `Monto` with accurate types and formatting

#### Scenario: Missing fields are handled explicitly

- **GIVEN** a BAC transaction email that omits a field
- **WHEN** the email is parsed
- **THEN** the omission is handled explicitly with no silently misnamed or dropped keys
