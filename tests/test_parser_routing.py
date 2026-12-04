import unittest

import path_setup  # noqa: F401  (adds src/ to sys.path)

from parsers.entities.bac.transaction import TransactionParser
from parsers.entities.bac.transfer import TransferParser
from parsers.factory import Entity, FactoryParser, OperationType

KASH_FROM = ('---------- Forwarded message ----------\n'
             'From: no-reply@kashlatam.com <no-reply@kashlatam.com>')
BAC_FROM = ('---------- Forwarded message ----------\n'
            'From: Notificación BAC '
            '<NotificacionBAC@baccredomatic.cr>')

KASH_TRANSFER_TEXT = ('Subject: ¡Tu transacción fue realizada correctamente!\n'
                      '¡Transferencia realizada, Cliente!')

BAC_TRANSFER_TEXT = ('Estimado(a) cliente: le comunica que realizo una '
                     'transferencia por un monto de 100')
BAC_TRANSACTION_TEXT = 'Se realizo una transaccion en su tarjeta'


class EntityDetectionTest(unittest.TestCase):

    def setUp(self):
        self.factory = FactoryParser()

    def test_kash_forwarded_sender(self):
        self.assertEqual(self.factory.get_entity(KASH_FROM), Entity.KASH)

    def test_bac_forwarded_sender(self):
        self.assertEqual(self.factory.get_entity(BAC_FROM), Entity.BAC)

    def test_unknown_sender(self):
        self.assertIsNone(
            self.factory.get_entity('From: someone@example.com'))


class OperationTypeTest(unittest.TestCase):

    def setUp(self):
        self.factory = FactoryParser()

    def test_kash_is_always_transfer(self):
        self.assertEqual(
            self.factory.get_operation_type(KASH_TRANSFER_TEXT, Entity.KASH),
            OperationType.TRANSFER)

    def test_kash_subject_transaction_keyword_is_ignored(self):
        self.assertEqual(
            self.factory.get_operation_type('Tu transaccion fue realizada',
                                           Entity.KASH),
            OperationType.TRANSFER)

    def test_bac_transfer_keyword(self):
        self.assertEqual(
            self.factory.get_operation_type(BAC_TRANSFER_TEXT, Entity.BAC),
            OperationType.TRANSFER)

    def test_bac_transaction_keyword(self):
        self.assertEqual(
            self.factory.get_operation_type(BAC_TRANSACTION_TEXT, Entity.BAC),
            OperationType.TRANSACTION)


class ParserSelectionTest(unittest.TestCase):

    def setUp(self):
        self.factory = FactoryParser()

    def test_bac_transfer_parser(self):
        parser = self.factory.get_parser(Entity.BAC, OperationType.TRANSFER)
        self.assertIsInstance(parser, TransferParser)

    def test_bac_transaction_parser(self):
        parser = self.factory.get_parser(Entity.BAC,
                                         OperationType.TRANSACTION)
        self.assertIsInstance(parser, TransactionParser)

    def test_unsupported_combination(self):
        with self.assertRaises(ValueError):
            self.factory.get_parser(Entity.KASH, OperationType.TRANSACTION)

    def test_resolution_path_matches_app_flow(self):
        text = BAC_FROM + '\n' + BAC_TRANSFER_TEXT
        entity = self.factory.get_entity(text)
        operation_type = self.factory.get_operation_type(text, entity)
        parser = self.factory.get_parser(entity, operation_type)
        self.assertIsInstance(parser, TransferParser)

    def test_unknown_entity_stops_resolution(self):
        entity = self.factory.get_entity('From: someone@example.com')
        self.assertIsNone(entity)
        with self.assertRaises(Exception):
            if not entity:
                raise Exception('Could not determine entity of the email.')


if __name__ == '__main__':
    unittest.main()
