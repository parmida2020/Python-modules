from abc import ABC, abstractmethod

from ex3.creature import Creature
from ex3.flame import Flameling, Pyrodon
from ex3.transform import Morphagon, Shiftling


class CreatureFactory(ABC):
    """Creates a family of creatures: a base one and an evolved one."""

    @abstractmethod
    def create_base(self) -> Creature:
        """Create the base creature of the family."""

    @abstractmethod
    def create_evolved(self) -> Creature:
        """Create the evolved creature of the family."""


class FlameFactory(CreatureFactory):
    """Family of fire creatures."""

    def create_base(self) -> Creature:
        return Flameling()

    def create_evolved(self) -> Creature:
        return Pyrodon()


class TransformCreatureFactory(CreatureFactory):
    """Family of creatures that can transform."""

    # The return types are more precise than Creature, so the caller
    # knows these creatures have transform() and revert()
    def create_base(self) -> Shiftling:
        return Shiftling()

    def create_evolved(self) -> Morphagon:
        return Morphagon()
