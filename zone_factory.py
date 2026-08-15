from typing import Any

class Zone:
    def __init__(self, data_zone: dict[str: Any]):
        self.prefix = data_zone["prefix"]
        self.name = data_zone["name"]
        self.color = data_zone.get("color", None)
        self.max_drones = data_zone.get("max_drones", 1)

class Start_hub(Zone):
    type = "start"

class End_hub(Zone):
    type = "end"

class Hub(Zone):
    type = "normal"


class ZoneFactory:
    @staticmethod
    def create(data: dict[str, Any]) -> Zone:
        zone_type = data["prefix"]

        if zone_type == "start_hub":
            return Start_hub(data)

        if zone_type == "end_hub":
            return End_hub(data)

        if zone_type == "hub":
            return Hub(data)

        raise ValueError(f"Unknown zone type: {zone_type}")

    
