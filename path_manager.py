from math import inf
from heapq import heappush, heappop
from typing import Any
from connection import Connection
from zone_factory import Zone


class Dijkstra:
    """
    Calculates optimal paths between zones in the map.

    This class provides pathfinding algorithms used by the
    simulation. Dijkstra's algorithm is used to find the shortest
    path based on movement costs.

    Attributes:
        zones (dict[str, Zone]): Zones keyed by name.
        connections (list[Connection]): All connections in the map.
        graph (dict[str, list[Connection]]): Adjacency list mapping
            a zone name to its connections.
    """

    def __init__(
            self,
            graph: dict[str, list[Connection]],
            zones: dict[str, Zone],
            connections: list[Connection],
            ) -> None:
        """
        Store references to the graph and its supporting data.

        Args:
            graph (dict[str, list[Connection]]): Adjacency list.
            zones (dict[str, Zone]): Zones keyed by name.
            connections (list[Connection]): All connections.
        """
        self.zones: dict[str, Zone] = zones
        self.connections: list[Connection] = connections
        self.graph: dict[str, list[Connection]] = graph

    def get_shortest_path(
            self,
            start: Zone,
            end: Zone,
            banned_zones: list[str],
            ) -> list[tuple[str, float]] | None:
        """
        Compute the lowest-cost path from start to end.

        Uses Dijkstra's algorithm over the graph, skipping any zone
        listed in ``banned_zones``. Priority zones are used as a
        secondary tie-break key in the heap so that, among equal
        costs, paths through more priority zones are explored first.

        Args:
            start (Zone): Zone to start from. If it is a start_hub
                its own cost is treated as zero.
            end (Zone): Destination zone.
            banned_zones (list[str]): Zone names that must not be
                entered. If ``start.name`` is banned, returns None.

        Returns:
            list[tuple[str, float]] | None: The path as a list of
            (zone_name, cumulative_cost) pairs in start-to-end
            order, or None if no path exists.
        """
        distances: dict[str, float] = {zone: inf for zone in self.zones.keys()}
        previous: dict[str, str | None] = {
            zone: None for zone in self.zones.keys()
        }
        heap: list[tuple[float, int, str]] = []
        if start.prefix == "start_hub":
            distances[start.name] = 0
            heappush(heap, (0, int(start.is_priority()), start.name))
        else:
            distances[start.name] = start.get_cost()
            heappush(heap, (start.get_cost(),
                            int(start.is_priority()),
                            start.name))
        if start.name in banned_zones:
            return None
        while (heap):
            node = heappop(heap)
            current_cost = node[0]
            current = node[2]
            if current_cost > distances[current]:
                continue
            if current == end.name:
                break
            for conn in self.graph[current]:
                detected_zone = conn.get_target_zone(current)
                if detected_zone in banned_zones:
                    continue
                new_cost = self.zones[detected_zone].get_cost() + current_cost
                if (
                    not self.zones[detected_zone].is_blocked()
                    and new_cost < distances[detected_zone]
                ):
                    distances[detected_zone] = new_cost
                    previous[detected_zone] = current
                    heappush(heap, (new_cost, int(
                                        self.zones[detected_zone].is_priority()
                                        ),
                                    detected_zone))
        path: list[tuple[str, float]] = []
        cursor: str | None = end.name

        while cursor is not None:
            path.append((cursor, distances[cursor]))
            cursor = previous[cursor]
        path.reverse()
        if path[0][0] != start.name:
            return None

        return path


class PathsProvider():
    """
    Calculates optimal paths between zones in the map.

    This class provides pathfinding algorithms used by the
    simulation. Dijkstra's algorithm is used to find the shortest
    path based on movement costs, while an additional k-shortest
    paths algorithm is used to generate alternative paths for
    better drone distribution.

    The generated paths can be used by the simulation to reduce
    congestion and handle multiple drones efficiently.

    Attributes:
        graph (dict[str, list[Connection]]): Adjacency list mapping
            a zone name to its connections.
        zones (dict[str, Zone]): Zones keyed by name.
        connections (list[Connection]): All connections in the map.
    """

    def __init__(
            self,
            graph: dict[str, list[Connection]],
            zones: dict[str, Zone],
            connections: list[Connection],
            ) -> None:
        """
        Store references to the graph and its supporting data.

        Args:
            graph (dict[str, list[Connection]]): Adjacency list.
            zones (dict[str, Zone]): Zones keyed by name.
            connections (list[Connection]): All connections.
        """
        self.zones: dict[str, Zone] = zones
        self.connections: list[Connection] = connections
        self.graph: dict[str, list[Connection]] = graph

    def get_shortest_paths(self, start: Zone, end: Zone) -> list[list[Any]]:
        """
        Generate candidate paths between two zones using Dijkstra
        and a k-shortest-style deviation step.

        The first path is the plain shortest path. For every prefix
        of that path, alternative neighbours that avoid the next
        step are explored, and any resulting path is added as a
        candidate. Candidates are sorted by total cost.

        Args:
            start (Zone): Zone to start from.
            end (Zone): Destination zone.

        Returns:
            list[list[Any]]: A list of [steps, cost] pairs, where
            ``steps`` is a list of (zone_name, cumulative_cost)
            tuples and ``cost`` is the total cost. Empty if no path
            exists.
        """
        paths: list[list[Any]] = []
        dijkstra = Dijkstra(self.graph, self.zones, self.connections)
        first_path = dijkstra.get_shortest_path(start, end, [])
        if not first_path:
            return paths
        paths.append([first_path, first_path[-1][1]])
        for i, node in enumerate(first_path):
            zone, cost = node
            if zone == end.name:
                break
            neighbors = self.graph[zone].copy()
            banned_zone = first_path[i + 1][0]
            banned_connection = [
                conn for conn in neighbors if
                conn.zone_a == banned_zone or
                conn.zone_b == banned_zone
            ][0]
            neighbors.remove(banned_connection)
            if len(neighbors) == 0:
                continue
            for conn in neighbors:
                detected_zone = conn.get_target_zone(zone)
                banned_zones = [z[0] for z in first_path[:i + 1]]
                if banned_zone != end.name:
                    banned_zones.append(banned_zone)
                path_chunk = dijkstra.get_shortest_path(
                    self.zones[detected_zone], end, banned_zones
                )
                if path_chunk:
                    global_cost = (
                        first_path[:i + 1][-1][1] + path_chunk[-1][1]
                    )
                    new_path = first_path[:i + 1] + path_chunk
                    paths.append([new_path, global_cost])
        paths.sort(key=lambda x: x[1])
        return (paths)

    def sort_paths(self, paths: list[list[Any]]) -> list[list[Any]]:
        """
        Sort paths by total cost, then by priority-zone count.

        All paths are first sorted ascending by cost. Among the
        paths that share the lowest cost, the group is re-sorted by
        the number of priority zones they visit, descending (more
        priority zones first). The list is modified in place and
        also returned for convenience.

        Args:
            paths (list[list[Any]]): Candidate [steps, cost] pairs.

        Returns:
            list[list[Any]]: The same list, sorted.
        """
        paths.sort(key=lambda p: p[1])
        if not paths or len(paths) == 1:
            return paths

        first_cost = paths[0][1]
        end = 0
        while end < len(paths) and paths[end][1] == first_cost:
            end += 1
        paths[:end] = sorted(
            paths[:end],
            key=lambda p: sum(
                self.zones[z[0]].zone == "priority" for z in p[0]
            ),
            reverse=True
        )
        return paths
