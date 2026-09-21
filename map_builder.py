from zone_factory import Zone
from connection import Connection


class Map:
    """
    Builds an adjacency-list graph from the map's zones and
    connections.

    The graph maps every zone name to the list of connections
    incident to that zone, so pathfinding code can look up a zone's
    neighbours in O(1).
    """

    def _build_graph(
            self,
            zones: dict[str, Zone],
            connections: list[Connection],
            ) -> dict[str, list[Connection]]:
        """
        Build an adjacency list from zones and connections.

        Every zone name becomes a key. Each connection is appended
        to the lists of both its endpoint zones, so every connection
        appears exactly twice in the graph — once per endpoint.

        Args:
            zones (dict[str, Zone]): Map of zone name to Zone object.
            connections (list[Connection]): All connections in the
                map.

        Returns:
            dict[str, list[Connection]]: Adjacency list mapping each
            zone name to the connections incident to it.
        """
        graph: dict[str, list[Connection]] = {}

        for zone in zones.values():
            graph[zone.name] = []

        for connection in connections:
            zone1: str = connection.zone_a
            zone2: str = connection.zone_b

            graph[zone1].append(connection)
            graph[zone2].append(connection)

        return (graph)
