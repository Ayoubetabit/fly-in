from zone_factory import Zone

class Drone:
    def __init__(self, drone_id: int, zones: list[Zone])->None:
        self.id = drone_id
        self.current_zone = [zone.name for zone in zones if zone.prefix == "start_hub"]
        self.visited = [zone.name for zone in zones if zone.prefix == "start_hub"]
        self.finished = False
