# from math import inf


class Connection():
    def __init__(self, connection_data: dict):
        self.zone_a: str = connection_data["zone_a"]
        self.zone_b: str = connection_data["zone_b"]
        self.max_capacity: int = connection_data.get("max_link_capacity", 1)
        self.capacity: int = 0
