from zone_factory import Zone
from connection import Connection

class Map:
    def __init__(self, data: dict):
        self.data = data
        self.zones: list[Zone] = []
        self.connections: list[Connection] = []
        self.graph = {}

    def add_zone(self, zones: Zone) -> None:
        self.zones = zones

    def add_connection(self, connections: Connection) -> None:
        self.connections = connections
    
    def _build_graph(self) -> None:
        for zone in self.zones:
            self.graph[zone.name] = []
        for connection in self.connections:
            zone1 = connection.zone_a
            zone2 = connection.zone_b
            self.graph[zone1].append(connection)
            self.graph[zone2].append(connection)

    def map_builder(self, zones: list[Zone], connections: list[Connection]):
            self.add_zone(zones)
            self.add_connection(connections)
            self._build_graph()
