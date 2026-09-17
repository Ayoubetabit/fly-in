from typing import Any
from math import inf


class Zone:
    """
    Represents a zone in the map where drones can move through.

    A zone can have different types such as start hub, end hub,
    or normal hub. Each zone can define additional attributes like
    color, capacity, and movement cost depending on its configuration.

    Attributes:
        prefix (str): Raw zone prefix from the config ("start_hub",
            "end_hub", or "hub").
        name (str): Unique identifier of the zone.
        color (str | None): Optional display color associated with
            the zone.
        colorized_name (str): The zone's name wrapped in ANSI color
            codes for terminal display.
        max_drones (float): Maximum number of drones allowed in the
            zone. Unlimited (inf) for start/end hubs.
        zone (str): Zone type ("normal", "blocked", "restricted", or
            "priority").
        capacity (int): Current number of drones occupying the zone.
    """

    COLORS: dict[str, str] = {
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
    RAINBOW: list[str] = [
            "\033[38;5;196m",
            "\033[38;5;208m",
            "\033[38;5;226m",
            "\033[38;5;46m",
            "\033[38;5;51m",
            "\033[38;5;21m",
            "\033[38;5;129m",
        ]
    RESET: str = "\033[0m"

    def __init__(self, data_zone: dict[str, Any]) -> None:
        """
        Initialize a zone from its parsed configuration data.

        Args:
            data_zone (dict[str, Any]): Parsed zone data, as produced
                by the Parser (prefix, name, color, zone_type,
                max_drones, ...).

        Raises:
            ValueError: If the zone is a start_hub or end_hub whose
                zone type is "blocked".
        """
        self.prefix: str = data_zone["prefix"]
        self.name: str = data_zone["name"]
        self.color: str | None = data_zone.get("color", None)
        self.colorized_name: str = self._colorize(self.name, self.color)
        self.max_drones: float
        if self.prefix in ["start_hub", "end_hub"]:
            self.max_drones = inf
        else:
            self.max_drones = data_zone.get("max_drones", 1)
        self.zone: str = data_zone.get("zone_type", "normal")
        if self.prefix in ["start_hub", "end_hub"] and self.zone == "blocked":
            raise ValueError("No path found for simulation to start.")
        self.capacity: int = 0

    def _colorize(self, text: str, color: str | None) -> str:
        """
        Wrap text in ANSI color codes for terminal display.

        Args:
            text (str): The text to colorize (typically a zone name).
            color (str | None): Color name to use. The special value
                "rainbow" colors each character with a different
                color from RAINBOW. Unknown or None colors leave the
                text uncolored (aside from the reset code).

        Returns:
            str: The colorized text, ending with the ANSI reset code.
        """
        if color == "rainbow":
            result: str = ""
            for i, char in enumerate(text):
                result += self.RAINBOW[i % len(self.RAINBOW)] + char

            return result + self.RESET

        color_key: str = color if color is not None else ""
        return f"{self.COLORS.get(color_key, '')}{text}{self.RESET}"

    def is_blocked(self) -> bool:
        """
        Check whether this zone is blocked.

        Returns:
            bool: True if the zone type is "blocked", False
            otherwise.
        """
        return bool(self.zone == "blocked")

    def is_priority(self) -> bool:
        """
        Check whether this zone is priority.

        Returns:
            bool: True if the zone type is "priority", False
            otherwise.
        """
        return bool(self.zone == "priority")

    def get_cost(self) -> float:
        """
        Get the movement cost, in turns, of entering this zone.

        Returns:
            float: inf for a blocked zone, 1 for normal or priority
            zones, 2 for a restricted zone.

        Raises:
            ValueError: If the zone type is not one of "blocked",
                "normal", "priority", or "restricted".
        """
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
    """
    Zone acting as the drones' starting point.

    A start hub has unlimited drone capacity and a movement cost of
    zero when used as the origin of a path.
    """

    type: str = "start"


class End_hub(Zone):
    """
    Zone acting as the drones' destination.

    An end hub has unlimited drone capacity. A drone that enters it
    is marked as finished.
    """

    type: str = "end"


class Hub(Zone):
    """
    A regular, non-start/end zone.

    A hub can be blocked, restricted, priority, or normal, and its
    max_drones defaults to 1 when not specified in the config.
    """

    type: str = "normal"


class ZoneFactory:
    """Builds the appropriate Zone subclass from parsed zone data."""

    @staticmethod
    def create(data: dict[str, Any]) -> Zone:
        """
        Create a Zone instance matching the data's prefix.

        Args:
            data (dict[str, Any]): Parsed zone data, must include a
                "prefix" key of "start_hub", "end_hub", or "hub".

        Returns:
            Zone: A Start_hub, End_hub, or Hub instance, depending on
            the prefix.

        Raises:
            ValueError: If the prefix is not one of "start_hub",
                "end_hub", or "hub".
        """
        zone_type: str = data["prefix"]

        if zone_type == "start_hub":
            return Start_hub(data)

        if zone_type == "end_hub":
            return End_hub(data)

        if zone_type == "hub":
            return Hub(data)

        raise ValueError(f"Unknown zone type: {zone_type}")
