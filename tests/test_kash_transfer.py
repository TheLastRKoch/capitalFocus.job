import unittest
from pathlib import Path

import path_setup  # noqa: F401  (adds src/ to sys.path)

from parsers.entities.kash.transfer import TransferParser as KashTransferParser
from parsers.factory import Entity, FactoryParser, OperationType
from services.validator import ValidatorService

FIXTURE_PATH = Path(__file__).resolve().parent / 'fixtures' / 'kash_transfer.html'
SCHEMA_PATH = 'src/schemas/kash_transfer.json'


def make_email(amount='₡2800.00',
               date='29/11/2026',
               time='07:20 pm',
               recipient='DESTINATARIO DE PRUEBA',
               concept='Pago huevos',
               include_concept=True):
    concept_html = (f'<p>Concepto</p><p>{concept}</p>' if include_concept
                    else '')
    return ('<html><body>'
            '<p>¡Transferencia realizada, Cliente!</p>'
            f'<p>Monto transferido</p><p>{amount}</p>'
            '<p>N° de referencia: 0000000000000000000000000</p>'
            f'<p>Fecha y hora</p><p>{date}</p><p>{time}</p>'
            f'<p>Destinatario</p><p>{recipient}</p>'
            '<p>+506 0000 0000</p>'
            f'{concept_html}'
            '<p>Método de pago</p><p>SINPE Móvil</p>'
            '</body></html>')


class KashTransferExtractionTest(unittest.TestCase):

    def setUp(self):
        self.parser = KashTransferParser()
        self.sample_html = FIXTURE_PATH.read_text(encoding='utf-8')

    def test_extracts_sample_transfer(self):
        data = self.parser.parse(self.sample_html)
        self.assertEqual(data['amount'], 2800.00)
        self.assertEqual(data['date'], '2026-11-29 19:20')
        self.assertEqual(data['recipient'], 'DESTINATARIO DE PRUEBA')
        self.assertEqual(data['concept'], 'Pago huevos')
        self.assertEqual(data['transactionType'], 'TRANSFERENCIA')

    def test_maps_commerce(self):
        mapped = self.parser.mapper(self.parser.parse(self.sample_html))
        self.assertEqual(mapped['commerce'],
                         'To DESTINATARIO DE PRUEBA For Pago huevos')
        self.assertEqual(mapped['amount'], 2800.00)
        self.assertEqual(mapped['date'], '2026-11-29 19:20')

    def test_morning_transfer(self):
        data = self.parser.parse(
            make_email(date='03/02/2027', time='08:05 am'))
        self.assertEqual(data['date'], '2027-02-03 08:05')

    def test_amount_with_thousands_separator(self):
        data = self.parser.parse(make_email(amount='₡12,500.50'))
        self.assertEqual(data['amount'], 12500.50)

    def test_amount_with_european_separators(self):
        data = self.parser.parse(make_email(amount='₡12.500,50'))
        self.assertEqual(data['amount'], 12500.50)

    def test_missing_sections_returns_empty(self):
        self.assertEqual(
            self.parser.parse('<html><body><p>Not a transfer</p></body></html>'),
            {})

    def test_missing_concept_returns_empty(self):
        data = self.parser.parse(make_email(include_concept=False))
        self.assertEqual(data, {})


class KashTransferSchemaTest(unittest.TestCase):

    def setUp(self):
        self.validator = ValidatorService(SCHEMA_PATH)

    def test_accepts_parsed_transfer(self):
        data = KashTransferParser().parse(
            make_email())
        valid, error = self.validator.validate(data)
        self.assertTrue(valid, error)

    def test_rejects_missing_field(self):
        data = KashTransferParser().parse(make_email())
        data.pop('concept')
        valid, _ = self.validator.validate(data)
        self.assertFalse(valid)

    def test_parser_declares_kash_schema(self):
        self.assertEqual(KashTransferParser().get_schema_path(), SCHEMA_PATH)


class KashTransferRoutingTest(unittest.TestCase):

    def setUp(self):
        self.factory = FactoryParser()
        self.sample_html = FIXTURE_PATH.read_text(encoding='utf-8')

    def test_fixture_resolves_to_kash_transfer_parser(self):
        text = self.sample_html
        entity = self.factory.get_entity(text)
        operation_type = self.factory.get_operation_type(text, entity)
        parser = self.factory.get_parser(entity, operation_type)
        self.assertEqual(entity, Entity.KASH)
        self.assertEqual(operation_type, OperationType.TRANSFER)
        self.assertIsInstance(parser, KashTransferParser)


if __name__ == '__main__':
    unittest.main()
