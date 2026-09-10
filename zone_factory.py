from typing import Any
from math import inf


class Zone:
    """
    Represents a zone in the map where drones can move through.

    A zone can have different types such as start hub, end hub,
    or normal hub. Each zone can define additional attributes like
    color, capacity, and movement cost depending on its configuration.

    Attributes:
        name (str): Unique identifier of the zone.
        color (str | None): Optional display color associated with the zone.
        max_drones (int): Maximum number of drones allowed in the zone.
    """
    COLORS = {
            "black": "\033[38;5;0m",
            "red": "\033[38;5;196m",
            "green": "\033[38;5;46m",
            "yellow": "\033[38;5;226m",
            "blue": "\033[38;5;21m",
            "purple": "\033[38;5;129m",
            "magenta": "\033[38;5;201m",
            "cyan": "\033[38;5;51m",
            "white": "\033[38;5;255m",
            "brown": "\033[38;5;130m",
            "orange": "\033[38;5;208m",
            "maroon": "\033[38;5;88m",
            "gold": "\033[38;5;220m",
            "darkred": "\033[38;5;124m",
            "violet": "\033[38;5;135m",
            "crimson": "\033[38;5;160m",
        }
    RAINBOW = [
            "\033[38;5;196m",
            "\033[38;5;208m",
            "\033[38;5;226m",
            "\033[38;5;46m",
            "\033[38;5;51m",
            "\033[38;5;21m",
            "\033[38;5;129m",
        ]
    RESET = "\033[0m"

    def __init__(self, data_zone: dict[str, Any]):
        self.prefix = data_zone["prefix"]
        self.name = data_zone["name"]
        self.color = data_zone.get("color", None)
        self.colorized_name = self._colorize(self.name, self.color)
        if self.prefix in ["start_hub", "end_hub"]:
            self.max_drones = inf
        else:
            self.max_drones = data_zone.get("max_drones", 1)
        self.zone = data_zone.get("zone_type", "normal")
        if self.prefix in ["start_hub", "end_hub"] and self.zone == "blocked":
            raise ValueError("No path found for simulation to start")
        self.capacity = 0

    def _colorize(self, text: str, color: str) -> str:
        if color == "rainbow":
            result: str = ""
            for i, char in enumerate(text):
                result += self.RAINBOW[i % len(self.RAINBOW)] + char

            return result + self.RESET

        return f"{self.COLORS.get(color, '')}{text}{self.RESET}"

    def is_blocked(self) -> bool:
        return bool(self.zone == "blocked")

    def get_cost(self) -> float:
        if self.zone == "blocked":
            return (inf)
        if self.zone == "normal":
            return (1)
        if self.zone == "priority":
            return (1)
        if self.zone == "restricted":
            return (2)
        raise ValueError(f"Unknown zone type: {self.zone}")


class Start_hub(Zone):
    type: str = "start"


class End_hub(Zone):
    type: str = "end"


class Hub(Zone):
    type: str = "normal"


class ZoneFactory:
    @staticmethod
    def create(data: dict[str, Any]) -> Zone:
        zone_type: str = data["prefix"]

        if zone_type == "start_hub":
            return Start_hub(data)

        if zone_type == "end_hub":
            return End_hub(data)

        if zone_type == "hub":
            return Hub(data)

        raise ValueError(f"Unknown zone type: {zone_type}")
