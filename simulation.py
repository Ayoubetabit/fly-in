from zone_factory import Zone, ZoneFactory
from connection import Connection
from map_builder import Map

class Simulation:
    def __init__(self, data):
        self.data = data
        self.zones: list[Zone] = self._create_zones()
        self.connections: list[Connection] = self._create_connections()
        self.map = Map(data)

    def _create_zones(self) -> set[Zone]:
        return [ZoneFactory().create(zone) for zone in self.data["zones"]]
            

    def _create_connections(self) -> list[Connection]:
        return [Connection(con) for con in self.data["connections"]]

    def get_map(self, type: str):
        self.map.map_builder(self.zones, self.connections)
        if type == "map":
            return self.map
        if type == "zones":
            return self.map.zones
        if type == "connection":
            return self.map.connections
        if type == "graph":
            return self.map.graph
