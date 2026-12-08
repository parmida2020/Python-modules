from datetime import datetime
from pydantic import BaseModel, Field, ValidationError


class SpaceStation(BaseModel):
    """Validate data reported by a space station."""

    station_id: str = Field(..., min_length=3, max_length=10)
    name: str = Field(..., min_length=1, max_length=50)
    crew_size: int = Field(..., ge=1, le=20)
    power_level: float = Field(..., ge=0.0, le=100.0)
    oxygen_level: float = Field(..., ge=0.0, le=100.0)
    last_maintenance: datetime
    is_operational: bool = True
    notes: str | None = Field(default=None, max_length=200)


def display_station(station: SpaceStation) -> None:
    """Print the station information."""
    status = "Operational" if station.is_operational else "Not operational"
    print(f"ID: {station.station_id}")
    print(f"Name: {station.name}")
    print(f"Crew: {station.crew_size} people")
    print(f"Power: {station.power_level}%")
    print(f"Oxygen: {station.oxygen_level}%")
    print(f"Status: {status}")


def main() -> None:
    """Demonstrate valid and invalid station creation."""
    print("Space Station Data Validation")
    print("=" * 40)

    try:
        station = SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=6,
            power_level=85.5,
            oxygen_level=92.3,
            last_maintenance=datetime(2026, 1, 15, 10, 30),
        )
        print("Valid station created:")
        display_station(station)
    except ValidationError as error:
        print(f"Unexpected error: {error}")
    except ValueError as error:
        print(f"Invalid date: {error}")

    print()
    print("=" * 40)

    try:
        SpaceStation(
            station_id="BAD001",
            name="Overcrowded Station",
            crew_size=25,  # invalid: the maximum is 20
            power_level=50.0,
            oxygen_level=60.0,
            last_maintenance=datetime(2026, 1, 15, 10, 30),
        )
    except ValidationError as e:
        print("Expected validation error:")
        for detail in e.errors():  # loop all validation err & return list
            print(detail["msg"])  # prints the err msg from each dict
    except ValueError as error:
        print(f"Invalid date: {error}")


if __name__ == "__main__":
    main()
