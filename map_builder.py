from zone_factory import Zone
from connection import Connection


class Map:
    def _build_graph(self, zones: Zone, connections: Connection) -> None:
        zones: list[Zone] = zones.values()
        graph: dict[str, list[Connection]] = {}

        for zone in zones:
            graph[zone.name] = []

        for connection in connections:
            zone1 = connection.zone_a
            zone2 = connection.zone_b

            graph[zone1].append(connection)
            graph[zone2].append(connection)

        return (graph)
