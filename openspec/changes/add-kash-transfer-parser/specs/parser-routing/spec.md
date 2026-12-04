# Spec Delta

## Purpose

Routes each financial notification email to the parser that matches both its sending entity and its operation type, so multiple banks with similar wording can be processed reliably.

## ADDED Requirements

### Requirement: Entity detection from the forwarded sender line

The system SHALL determine the email entity from the forwarded `From:` line contained in the email body. A `From:` value at `no-reply@kashlatam.com` SHALL identify Kash, and a `From:` value from `NotificacionBAC@baccredomatic.cr` SHALL identify BAC. When no supported entity is recognized, the system MUST report an error for that email instead of selecting an arbitrary parser.

#### Scenario: Kash forwarded email
- **WHEN** the email body contains `From: no-reply@kashlatam.com`
- **THEN** the entity is identified as Kash

#### Scenario: BAC forwarded email
- **WHEN** the email body contains `From: Notificación BAC <NotificacionBAC@baccredomatic.cr>`
- **THEN** the entity is identified as BAC

#### Scenario: Unknown sender
- **WHEN** the email body contains no recognized forwarded sender
- **THEN** processing fails with an error and no parser is selected

### Requirement: Entity-aware parser selection

The system SHALL select a parser by the combination of entity and operation type. A request for an entity/operation combination that has no registered parser MUST raise an error naming the missing combination.

#### Scenario: Kash transfer selection
- **WHEN** the entity is Kash and the operation type is transfer
- **THEN** the Kash transfer parser is selected

#### Scenario: Unsupported combination
- **WHEN** the entity is Kash and the operation type is transaction
- **THEN** the system raises an error because no parser is registered for that combination

### Requirement: Kash transfers are classified as transfers

For Kash emails, the system SHALL treat the notification as a transfer even when its text also contains the word "transacción", as in the subject "Tu transacción fue realizada correctamente".

#### Scenario: Kash text contains both operation keywords
- **WHEN** a Kash email contains both "transferencia" and "transacción"
- **THEN** the resolved operation type is transfer

### Requirement: Parser-owned validation schema

The system SHALL validate extracted data using the schema declared by the selected parser, so parsers for different entities can use different schemas without changing the routing contract.

#### Scenario: Kash parser validation
- **WHEN** the Kash transfer parser returns extracted data
- **THEN** validation uses the schema declared for the Kash transfer parser

#### Scenario: BAC parser validation
- **WHEN** a BAC parser returns extracted data
- **THEN** validation continues to use the BAC schema for that operation type
