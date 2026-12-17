from abc import ABC, abstractmethod


class Creature(ABC):
    """Base class of every creature in the sandbox."""

    def __init__(self, name: str, creature_type: str) -> None:
        self.name: str = name
        self.creature_type: str = creature_type

    @abstractmethod
    def attack(self) -> str:
        """Return the message of the creature's attack."""

    def describe(self) -> str:
        """Return the standard description, the same for every creature."""
        return f"{self.name} is a {self.creature_type} type Creature"
