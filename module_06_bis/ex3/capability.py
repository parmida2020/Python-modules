from abc import ABC, abstractmethod


class TransformCapability(ABC):
    """An ability that only some creatures have.

    It does NOT inherit from Creature: it is a separate skill that a
    creature can add, not something every creature must have.
    """

    # Remembers whether the creature is currently transformed
    is_transformed: bool = False

    @abstractmethod
    def transform(self) -> str:
        """Change into the transformed form and return a message."""

    @abstractmethod
    def revert(self) -> str:
        """Go back to the normal form and return a message."""
