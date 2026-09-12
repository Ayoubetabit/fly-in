class Connection():
    """
    Represents a connection between two zones in the map.

    Connections define the possible movements between zones and
    can have restrictions such as maximum drone capacity.

    Attributes:
        zone_a (str): Name of the first connected zone.
        zone_b (str): Name of the second connected zone.
        max_capacity (int): Maximum number of drones that can use
            this connection simultaneously.
    """
    def __init__(self, connection_data: dict):
        self.zone_a: str = connection_data["zone_a"]
        self.zone_b: str = connection_data["zone_b"]
        self.max_capacity: int = connection_data.get("max_link_capacity", 1)
        self.capacity: int = 0

    def get_target_zone(self, current_zone: str) -> str:
        detected_zone: str
        if self.zone_a == current_zone:
            detected_zone = self.zone_b
        if self.zone_b == current_zone:
            detected_zone = self.zone_a
        return (detected_zone)
