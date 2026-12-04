import re
from typing import Dict, Any
from bs4 import BeautifulSoup
from parsers.base import BaseParser
from utils.date import DateUtils
from environment import TARGET_FORMAT


class TransferParser(BaseParser):
    """A parser for Kash transfers."""

    def __init__(self):
        self._AMOUNT_PATTERN = r'Monto transferido\s*[₡$]?\s*([\d.,]+)'
        self._DATE_PATTERN = (r'Fecha y hora\s*(\d{1,2}/\d{1,2}/\d{4})'
                              r'\s*(\d{1,2}:\d{2}\s*[ap]m)')
        self._RECIPIENT_PATTERN = r'Destinatario\s*([^\n]+)'
        self._CONCEPT_PATTERN = r'Concepto\s*([^\n]+)'
        self.DATE_SOURCE_FORMAT = '%d/%m/%Y %I:%M %p'
        self.date_utils = DateUtils()

    def parse(self, html_raw_text: str) -> Dict[str, Any]:
        """
        Parses a Kash transfer from an HTML string.

        Args:
            html_raw_text: The raw HTML string of the transfer email.

        Returns:
            A dictionary of the transfer details, or an empty dictionary
            if the transfer sections are not found.
        """
        content = self._extract_visible_text(html_raw_text)

        amount_match = re.search(self._AMOUNT_PATTERN, content,
                                 re.DOTALL)
        date_match = re.search(self._DATE_PATTERN, content,
                               re.IGNORECASE | re.DOTALL)
        recipient_match = re.search(self._RECIPIENT_PATTERN, content)
        concept_match = re.search(self._CONCEPT_PATTERN, content)

        if not (amount_match and date_match and recipient_match
                and concept_match):
            return {}

        recipient = recipient_match.group(1).strip()
        concept = concept_match.group(1).strip()
        if not recipient or not concept:
            return {}

        return {
            'date':
            self.date_utils.formatter(
                f'{date_match.group(1)} {date_match.group(2)}',
                self.DATE_SOURCE_FORMAT, TARGET_FORMAT),
            'amount':
            self._normalize_amount(amount_match.group(1)),
            'recipient':
            recipient,
            'concept':
            concept,
            'transactionType':
            'TRANSFERENCIA',
        }

    @staticmethod
    def _extract_visible_text(html_raw_text: str) -> str:
        """
        Extracts the visible text of the email, one trimmed line per node.

        Args:
            html_raw_text: The raw HTML string to process.

        Returns:
            The visible text with blank lines removed.
        """
        soup = BeautifulSoup(html_raw_text, 'html.parser')
        for tag in soup(['script', 'style']):
            tag.decompose()
        lines = (line.strip() for line in soup.get_text('\n').splitlines())
        return '\n'.join(line for line in lines if line)

    @staticmethod
    def _normalize_amount(raw_value: str) -> float:
        """
        Converts a localized amount string into a float.

        The rightmost dot or comma is treated as the decimal separator and
        the other separator is removed.

        Args:
            raw_value: The amount text without the currency symbol.

        Returns:
            The amount as a float.
        """
        cleaned = re.sub(r'[^\d.,]', '', raw_value)
        if not cleaned:
            raise ValueError(f'Invalid amount: {raw_value}')

        separator_index = max(cleaned.rfind('.'), cleaned.rfind(','))
        if separator_index == -1:
            return float(cleaned)

        integer_part = re.sub(r'[.,]', '', cleaned[:separator_index])
        decimal_part = cleaned[separator_index + 1:]
        return float(f'{integer_part}.{decimal_part}')

    def get_schema_path(self) -> str:
        """
        Returns the path of the JSON schema used to validate Kash transfers.
        """
        return 'src/schemas/kash_transfer.json'

    def get_mapper_schema(self) -> Dict[str, Any]:
        """
        Returns the schema for the JsonMapperService.
        """
        return {
            'date': 'date',
            'amount': 'amount',
            'recipient': 'recipient',
            'concept': 'concept',
            'transactionType': 'transactionType',
        }

    def mapper(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Maps the parsed data and adds the composed commerce field.
        """
        mapped_json = super().mapper(data)
        recipient = data.get('recipient', '')
        concept = data.get('concept', '')
        mapped_json['commerce'] = f'To {recipient} For {concept}'
        return mapped_json
