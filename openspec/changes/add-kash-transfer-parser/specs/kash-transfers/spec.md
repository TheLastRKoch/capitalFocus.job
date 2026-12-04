# Spec Delta

## Purpose

Extracts standardized transfer details from Kash notification emails so they can be validated and stored alongside transactions from other entities.

## ADDED Requirements

### Requirement: Kash transfer amount extraction

The system SHALL extract the transferred amount from the Kash "Monto transferido" section and return it as a numeric value without currency symbols or thousands separators.

#### Scenario: Colon-denominated amount
- **WHEN** the Kash email shows `₡2800.00` under "Monto transferido"
- **THEN** the extracted amount is the number `2800.00`

#### Scenario: Amount with thousands separator
- **WHEN** the Kash email shows `₡12,500.50` under "Monto transferido"
- **THEN** the extracted amount is the number `12500.50`

### Requirement: Kash transfer date and time extraction

The system SHALL extract the "Fecha y hora" values, which use a `dd/mm/yyyy` date and a 12-hour time with `am`/`pm`, and normalize them to the job's target format `YYYY-MM-DD HH:MM` in 24-hour time.

#### Scenario: Afternoon transfer
- **WHEN** the Kash email shows date `29/11/2026` and time `07:20 pm`
- **THEN** the normalized date is `2026-11-29 19:20`

#### Scenario: Morning transfer
- **WHEN** the Kash email shows date `03/02/2027` and time `08:05 am`
- **THEN** the normalized date is `2027-02-03 08:05`

### Requirement: Kash transfer commerce extraction

The system SHALL build the commerce value from the "Destinatario" and "Concepto" sections using the format `To <recipient> For <concept>`, preserving the text of both values.

#### Scenario: Recipient and concept present
- **WHEN** the recipient is `DESTINATARIO DE PRUEBA` and the concept is `Pago huevos`
- **THEN** the commerce value is `To DESTINATARIO DE PRUEBA For Pago huevos`

### Requirement: Kash transfer detection failure

The system SHALL return no transfer data when the email does not contain the Kash transfer sections it needs, so the email can be reported as a processing error rather than stored with partial data.

#### Scenario: Missing transfer sections
- **WHEN** the email does not contain the "Monto transferido", "Fecha y hora", or transfer detail sections
- **THEN** the parser returns no transfer data and processing reports a validation error
