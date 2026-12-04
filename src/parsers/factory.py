from enum import Enum, auto
from typing import Optional
from parsers.base import BaseParser
from parsers.entities.bac.transaction import TransactionParser
from parsers.entities.bac.transfer import TransferParser
from parsers.entities.kash.transfer import TransferParser as KashTransferParser
from utils.text import TextUtils


class OperationType(Enum):
    """Enumeration of supported operation types."""
    TRANSACTION = auto()
    TRANSFER = auto()


class Entity(Enum):
    """Enumeration of supported email entities."""
    BAC = auto()
    KASH = auto()


class FactoryParser:
    """A factory for creating parsers."""

    def __init__(self) -> None:
        """Initializes the FactoryParser."""
        self._parsers = {
            (Entity.BAC, OperationType.TRANSACTION): TransactionParser(),
            (Entity.BAC, OperationType.TRANSFER): TransferParser(),
            (Entity.KASH, OperationType.TRANSFER): KashTransferParser(),
        }
        self.text_utils = TextUtils()

    def get_parser(self, entity: Entity,
                   operation_type: OperationType) -> BaseParser:
        """
        Gets the parser for the given entity and operation type.

        Args:
            entity: The email entity.
            operation_type: The type of operation.

        Returns:
            The parser for the given entity and operation type.

        Raises:
            ValueError: If no parser is found for the combination.
        """
        parser = self._parsers.get((entity, operation_type))
        if not parser:
            raise ValueError(
                f'No parser found for entity {entity.name} and operation '
                f'type {operation_type.name}')
        return parser

    def get_entity(self, text: str) -> Optional[Entity]:
        """
        Determines the email entity from the forwarded sender information.

        Args:
            text: The text to analyze.

        Returns:
            The entity, or None if undetermined.
        """
        normalized_text = self.text_utils.normalize_text(text).lower()
        if 'kashlatam.com' in normalized_text:
            return Entity.KASH
        if 'baccredomatic.cr' in normalized_text:
            return Entity.BAC
        return None

    def get_operation_type(self,
                           text: str,
                           entity: Optional[Entity] = None
                           ) -> Optional[OperationType]:
        """
        Determines the operation type from the given text.

        Args:
            text: The text to analyze.
            entity: The resolved email entity, if known.

        Returns:
            The operation type, or None if undetermined.
        """
        if entity is Entity.KASH:
            return OperationType.TRANSFER

        normalized_text = self.text_utils.normalize_text(text).lower()
        if 'transferencia' in normalized_text:
            return OperationType.TRANSFER
        if 'transaccion' in normalized_text:
            return OperationType.TRANSACTION
        return None
