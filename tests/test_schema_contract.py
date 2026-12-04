import unittest

import path_setup  # noqa: F401  (adds src/ to sys.path)

from parsers.entities.bac.transaction import TransactionParser
from parsers.entities.bac.transfer import TransferParser
from services.validator import ValidatorService


class ParserSchemaContractTest(unittest.TestCase):

    def test_bac_transaction_schema_path(self):
        parser = TransactionParser()
        self.assertEqual(parser.get_schema_path(),
                         'src/schemas/transaction.json')
        self.assertIsInstance(ValidatorService(parser.get_schema_path()),
                              ValidatorService)

    def test_bac_transfer_schema_path(self):
        parser = TransferParser()
        self.assertEqual(parser.get_schema_path(),
                         'src/schemas/transfer.json')
        self.assertIsInstance(ValidatorService(parser.get_schema_path()),
                              ValidatorService)


if __name__ == '__main__':
    unittest.main()
