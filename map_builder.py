from zone_factory import Zone
from connection import Connection

class Map:
    def __init__(self, data: dict):
        self.data = data
        self.zones: list[Zone] = []
        self.connections: list[Connection] = []
        self.graph = {}

    def build(self, zones: dict[str, Zone], connections: list[Connection]):
        self.zones = zones.values()
        self.connections = connections
        self._build_graph()
        

    def _build_graph(self):
        self.graph.clear()

        for zone in self.zones:
            self.graph[zone.name] = []

        for connection in self.connections:
            zone1 = connection.zone_a
            zone2 = connection.zone_b

            self.graph[zone1].append(connection)
            self.graph[zone2].append(connection)
