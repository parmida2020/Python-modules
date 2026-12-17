from abc import ABC, abstractmethod
from typing import Any, Protocol


class DataProcessor(ABC):
    """Common interface shared by every data processor."""

    # Display name, each child class gives its own
    name: str = "Data Processor"

    def __init__(self) -> None:
        # Ingested data waiting to be extracted (oldest item first)
        self._storage: list[str] = []
        # Rank given to the next item that leaves the processor
        self._next_rank: int = 0
        # How many items this processor has ingested in total
        self._total_processed: int = 0

    @abstractmethod
    def validate(self, data: Any) -> bool:
        """Return True if this processor can ingest the data."""

    @abstractmethod
    def ingest(self, data: Any) -> None:
        """Convert the data to strings and store them."""

    def _store(self, item: str) -> None:
        """Save one item and count it."""
        self._storage.append(item)
        self._total_processed += 1

    def output(self) -> tuple[int, str]:
        """Remove and return the oldest stored item with its rank."""
        if not self._storage:
            raise IndexError("No data to output")
        value = self._storage.pop(0)
        rank = self._next_rank
        self._next_rank += 1
        return rank, value

    @property
    def total_processed(self) -> int:
        """Number of items ingested since the processor was created."""
        return self._total_processed

    @property
    def remaining(self) -> int:
        """Number of items still waiting to be extracted."""
        return len(self._storage)


class NumericProcessor(DataProcessor):
    """Processes int, float, and lists of both."""

    name = "Numeric Processor"

    @staticmethod
    def _is_number(value: Any) -> bool:
        # bool is a subclass of int, so we exclude it on purpose
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(self._is_number(item) for item in data)
        return self._is_number(data)

    def ingest(self, data: int | float | list[int | float]) -> None:
        if not self.validate(data):
            raise ValueError("Improper numeric data")
        items = data if isinstance(data, list) else [data]
        for item in items:
            self._store(str(item))


class TextProcessor(DataProcessor):
    """Processes str and lists of str."""

    name = "Text Processor"

    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(isinstance(item, str) for item in data)
        return isinstance(data, str)

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise ValueError("Improper text data")
        items = data if isinstance(data, list) else [data]
        for item in items:
            self._store(item)


class LogProcessor(DataProcessor):
    """Processes a dict of str pairs and lists of such dicts."""

    name = "Log Processor"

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
            self._store(": ".join(item.values()))


class ExportPlugin(Protocol):
    """Anything with a matching process_output method is a valid plugin."""

    def process_output(self, data: list[tuple[int, str]]) -> None:
        ...


class CSVExportPlugin:
    """Prints the values on one line, separated by commas."""

    def process_output(self, data: list[tuple[int, str]]) -> None:
        values = [self._escape(value) for _, value in data]
        print("CSV Output:")
        print(",".join(values))

    @staticmethod
    def _escape(value: str) -> str:
        # A value containing a comma, quote or newline must be quoted
        if any(char in value for char in ',"\n'):
            return '"' + value.replace('"', '""') + '"'
        return value


class JSONExportPlugin:
    """Prints the values as a JSON object: {"item_<rank>": "<value>"}."""

    def process_output(self, data: list[tuple[int, str]]) -> None:
        pairs = [
            f'"item_{rank}": "{self._escape(value)}"'
            for rank, value in data
        ]
        print("JSON Output:")
        print("{" + ", ".join(pairs) + "}")

    @staticmethod
    def _escape(value: str) -> str:
        # Backslash first, otherwise we would escape our own escapes
        return value.replace("\\", "\\\\").replace('"', '\\"')


class DataStream:
    """Sends each element of a stream to a processor that accepts it."""

    def __init__(self) -> None:
        self._processors: list[DataProcessor] = []

    def register_processor(self, proc: DataProcessor) -> None:
        """Add a processor to the stream."""
        self._processors.append(proc)

    def process_stream(self, stream: list[Any]) -> None:
        """Route every element to the first processor that accepts it."""
        for element in stream:
            for proc in self._processors:
                if proc.validate(element):
                    proc.ingest(element)
                    break
            else:
                # No processor accepted this element (the loop never broke)
                print("DataStream error - Can't process element in stream: "
                      f"{element}")

    def print_processors_stats(self) -> None:
        """Print how many items each processor handled and still holds."""
        print("== DataStream statistics ==")
        if not self._processors:
            print("No processor found, no data")
            return
        for proc in self._processors:
            print(f"{proc.name}: total {proc.total_processed} items "
                  f"processed, remaining {proc.remaining} on processor")

    def output_pipeline(self, nb: int, plugin: ExportPlugin) -> None:
        """Take up to nb items from each processor and export them."""
        for proc in self._processors:
            # A processor may hold fewer than nb items
            count = min(nb, proc.remaining)
            if count == 0:
                continue
            data = [proc.output() for _ in range(count)]
            plugin.process_output(data)


def main() -> None:
    print("=== Code Nexus - Data Pipeline ===")

    print("Initialize Data Stream...")
    stream = DataStream()
    stream.print_processors_stats()

    print("Registering Processors")
    stream.register_processor(NumericProcessor())
    stream.register_processor(TextProcessor())
    stream.register_processor(LogProcessor())

    first_batch: list[Any] = [
        "Hello world",
        [3.14, -1, 2.71],
        [
            {"log_level": "WARNING",
             "log_message": "Telnet access! Use ssh instead"},
            {"log_level": "INFO", "log_message": "User wil is connected"},
        ],
        42,
        ["Hi", "five"],
    ]
    print(f"Send first batch of data on stream: {first_batch}")
    stream.process_stream(first_batch)
    stream.print_processors_stats()

    print("Send 3 processed data from each processor to a CSV plugin:")
    stream.output_pipeline(3, CSVExportPlugin())
    stream.print_processors_stats()

    second_batch: list[Any] = [
        21,
        ["I love AI", "LLMs are wonderful", "Stay healthy"],
        [
            {"log_level": "ERROR", "log_message": "500 server crash"},
            {"log_level": "NOTICE",
             "log_message": "Certificate expires in 10 days"},
        ],
        [32, 42, 64, 84, 128, 168],
        "World hello",
    ]
    print(f"Send another batch of data: {second_batch}")
    stream.process_stream(second_batch)
    stream.print_processors_stats()

    print("Send 5 processed data from each processor to a JSON plugin:")
    stream.output_pipeline(5, JSONExportPlugin())
    stream.print_processors_stats()


if __name__ == "__main__":
    main()
