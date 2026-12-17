from abc import ABC, abstractmethod
from typing import Any


class DataProcessor(ABC):
    """Common interface shared by every data processor."""

    def __init__(self) -> None:
        # Ingested data waiting to be extracted (oldest item first)
        self._storage: list[str] = []
        # Rank given to the next item that leaves the processor
        self._next_rank: int = 0

    @abstractmethod
    def validate(self, data: Any) -> bool:
        """Return True if this processor can ingest the data."""

    @abstractmethod
    def ingest(self, data: Any) -> None:
        """Convert the data to strings and store them."""

    def output(self) -> tuple[int, str]:
        """Remove and return the oldest stored item with its rank."""
        if not self._storage:
            raise IndexError("No data to output")
        value = self._storage.pop(0)
        rank = self._next_rank
        self._next_rank += 1
        return rank, value


class NumericProcessor(DataProcessor):
    """Processes int, float, and lists of both."""

    @staticmethod
    def _is_number(value: Any) -> bool:
        # bool is a subclass of int, so we exclude it on purpose
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    def validate(self, data: Any) -> bool:
        # accepts either a single num or a list containing only numbers
        if isinstance(data, list):
            return all(self._is_number(item) for item in data)
        # if data is a list it will validate each item in list using is_number
        # all() returns True if every item passes
        return self._is_number(data)
        # if its not a list,will only check the value by itself

    def ingest(self, data: int | float | list[int | float]) -> None:
        if not self.validate(data):
            raise ValueError("Improper numeric data")
        items = data if isinstance(data, list) else [data]
        for item in items:
            self._storage.append(str(item))


class TextProcessor(DataProcessor):
    """Processes str and lists of str."""

    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(isinstance(item, str) for item in data)
        return isinstance(data, str)

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise ValueError("Improper text data")
        items = data if isinstance(data, list) else [data]
        for item in items:
            self._storage.append(item)


class LogProcessor(DataProcessor):
    """Processes a dict of str pairs and lists of such dicts."""

    @staticmethod
    def _is_log(value: Any) -> bool:
        return isinstance(value, dict) and all(
            isinstance(key, str) and isinstance(val, str)
            for key, val in value.items()
        )

    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(self._is_log(item) for item in data)
        return self._is_log(data)

    def ingest(self, data: dict[str, str] | list[dict[str, str]]) -> None:
        if not self.validate(data):
            raise ValueError("Improper log data")
        items = data if isinstance(data, list) else [data]
        for item in items:
            # {'log_level': 'ERROR', 'log_message': 'Oops'} -> "ERROR: Oops"
            self._storage.append(": ".join(item.values()))


def main() -> None:
    print("=== Code Nexus - Data Processor ===")

    print("\nTesting Numeric Processor...")
    numeric = NumericProcessor()
    print(f"Trying to validate input '42': {numeric.validate(42)}")
    print(f"Trying to validate input 'Hello': {numeric.validate('Hello')}")
    print("Test invalid ingestion of string 'foo' without prior validation:")
    try:
        numeric.ingest("foo")  # mypy warning expected
    except ValueError as error:
        print(f"Got exception: {error}")
    numbers: list[int | float] = [1, 2, 3, 4, 5]
    print(f"Processing data: {numbers}")
    numeric.ingest(numbers)
    print("Extracting 3 values...")
    for _ in range(3):
        rank, value = numeric.output()
        print(f"Numeric value {rank}: {value}")

    print("\nTesting Text Processor...")
    text = TextProcessor()
    print(f"Trying to validate input '42': {text.validate(42)}")
    words = ["Hello", "Nexus", "World"]
    print(f"Processing data: {words}")
    text.ingest(words)
    print("Extracting 1 value...")
    rank, value = text.output()
    print(f"Text value {rank}: {value}")

    print("\nTesting Log Processor...")
    logs = LogProcessor()
    print(f"Trying to validate input 'Hello': {logs.validate('Hello')}")
    entries = [
        {"log_level": "NOTICE", "log_message": "Connection to server"},
        {"log_level": "ERROR", "log_message": "Unauthorized access!!"},
    ]
    print(f"Processing data: {entries}")
    logs.ingest(entries)
    print("Extracting 2 values...")
    for _ in range(2):
        rank, value = logs.output()
        print(f"Log entry {rank}: {value}")


if __name__ == "__main__":
    main()
