from typing import Any
from zone_factory import Zone, ZoneFactory
from connection import Connection
from map_builder import Map
from drone import Drone
from path_manager import PathsProvider
from copy import copy


class Simulation:
    """
    Controls the drone movement simulation.

    The simulation manages drones, their assigned paths, and the
    state of zones and connections during each turn.

    Each turn, the simulation checks available movements, validates
    zone and connection capacities, updates drone positions, and
    continues until all drones reach the destination.

    Attributes:
        data (dict[str, Any]): Dictionary of data parsed from config file
        zones (dict[str, Zone]): Dictionary of zone name as key and zone
            object as value
        connections (list[Connection]): Collection of all connections
            in the map.
        drones (list[Drone]): Collection of drones participating
            in the simulation.
        map (Map): Map object containing grph, zones and connections.
        graph (dict[str, list[Connection]]): Adjacency list mapping a
            zone name to its connections.
        nb_drones (int): Number of drones in this simulation.
        path_finder (PathsProvider): PathsProvider object to get the
            list of shortest paths.
    """
    def __init__(self, data: dict[str, Any]) -> None:
        """
        Initialise the simulation from parsed configuration data.

        Builds the zones, connections, graph, path finder, and the
        drones that will take part in the run.

        Args:
            data (dict[str, Any]): Parsed configuration, containing
                nb_drones, zones, and connections.
        """
        self.data: dict[str, Any] = data
        self.zones: dict[str, Zone] = self._create_zones()
        self.connections: list[Connection] = self._create_connections()
        self.map: Map = Map()
        self.graph: dict[str, list[Connection]] = \
            self._get_map(self.zones, self.connections)
        self.nb_drones: int = self.data["nb_drones"]
        self.path_finder: PathsProvider = PathsProvider(
            self.graph, self.zones, self.connections
        )
        self.drones: list[Drone] = self._create_drones()

    def _create_drones(self) -> list[Drone]:
        """
        Create the drones that will take part in the simulation.

        Each drone is initialised at the map's start hub and shares
        the simulation's zones and graph.

        Returns:
            list[Drone]: Drones numbered from 1 to nb_drones.
        """
        return [
            Drone(i + 1, self.zones, self.graph)
            for i in range(self.nb_drones)
        ]

    def _create_zones(self) -> dict[str, Zone]:
        """
        Build the zone objects for this map.

        Each entry from the parsed configuration is passed through
        ZoneFactory so the correct Zone subclass (Start_hub,
        End_hub, or Hub) is created.

        Returns:
            dict[str, Zone]: Map of zone name to Zone object.
        """
        return {
            zone["name"]: ZoneFactory().create(zone)
            for zone in self.data["zones"]
        }

    def _create_connections(self) -> list[Connection]:
        """
        Build the connection objects for this map.

        Returns:
            list[Connection]: All connections declared in the
            configuration.
        """
        return [Connection(con) for con in self.data["connections"]]

    def _get_map(self, zones: dict[str, Zone],
                 connection: list[Connection]
                 ) -> dict[str, list[Connection]]:
        """
        Build the adjacency list for a given set of zones and
        connections.

        Thin wrapper over Map._build_graph so trials in
        pre_simulation can build a graph for their own copied world.

        Args:
            zones (dict[str, Zone]): Map of zone name to Zone object.
            connection (list[Connection]): Connections for this map.

        Returns:
            dict[str, list[Connection]]: Adjacency list keyed by
            zone name.
        """
        return self.map._build_graph(zones, connection)

    def _reset_connections(self, drones: list[Drone]) -> None:
        for drone in drones:
            if drone.current_link:
                if not drone.on_road:
                    drone.current_link.capacity -= 1
                    drone.current_link = None

    def pre_simulation(self, paths: list[list[Any]]) -> list[list[Any]]:
        """
        Choose the smallest useful subset of candidate paths.

        Runs a fake turn-by-turn simulation for each prefix of the
        (priority-sorted) candidate list, starting from one path and
        adding one more at a time. Stops as soon as adding a path no
        longer reduces the total number of turns. On a tie in turns,
        the newly added path is kept only if it visits at least as
        many priority zones as the previous one.

        Args:
            paths (list[list[Any]]): Candidate [steps, cost] pairs
                from PathsProvider.get_shortest_paths.

        Returns:
            list[list[Any]]: The prefix of the sorted candidate paths
            list that minimised (or tied for minimising) the number of
            turns.
        """
        if len(paths) <= 1:
            return paths

        best_paths: int = 1
        best_turns: int | None = None
        paths = self.path_finder.sort_paths(paths)

        for i in range(len(paths)):
            tmp_paths = [p.copy() for p in paths[:i + 1]]

            zones = {k: copy(v) for k, v in self.zones.items()}
            connections = [copy(c) for c in self.connections]
            graph = self._get_map(zones, connections)

            start_name = next(
                z.name for z in zones.values() if z.prefix == "start_hub"
            )
            zones[start_name].capacity = self.nb_drones

            drones = []
            for d in self.drones:
                nd = copy(d)
                nd.zones = zones
                nd.graph = graph
                nd.chosen_path = []
                nd.current_zone = start_name
                nd.current_link = None
                nd.finished = False
                nd.on_road = False
                drones.append(nd)

            for d in drones:
                tmp_paths = d.chose_path(tmp_paths, self.path_finder)

            turnes = 1
            while not all(d.finished for d in drones):
                for d in drones:
                    d.move(fake=True)
                self._reset_connections(drones)
                if all(d.finished for d in drones):
                    break
                turnes += 1
            if best_turns is None or turnes < best_turns:
                best_turns = turnes
                best_paths = i + 1
            elif turnes == best_turns:
                if i == len(paths) - 1:
                    best_paths = i + 1
                    continue
                new_prio = sum(
                    self.zones[z[0]].zone == "priority"
                    for z in paths[i + 1][0]
                )
                prev_prio = sum(
                    self.zones[z[0]].zone == "priority" for
                    z in paths[i][0]
                )
                if new_prio >= prev_prio:
                    best_paths = i + 1
                else:
                    break
            else:
                break

        return paths[:best_paths]

    def run(self) -> None:
        """
        Run the full simulation end to end.

        Resets the start zone's capacity to the number of drones,
        fetches the shortest paths, narrows them down with
        pre_simulation, assigns a path to each drone, then advances
        the simulation one turn at a time — printing each drone's
        movement — until every drone has reached the end hub.

        Raises:
            ValueError: If no usable path exists between start and
                end.
        """
        self.start: Zone = [
            zone for zone in self.zones.values()
            if zone.prefix == "start_hub"
        ][0]
        self.start.capacity = self.nb_drones
        end: Zone = [
            zone for zone in self.zones.values()
            if zone.prefix == "end_hub"
        ][0]
        paths: list[list[Any]] = (
            self.path_finder.get_shortest_paths(self.start, end)
        )
        paths = self.pre_simulation(paths)
        if len(paths) == 0:
            raise ValueError("Unavailable path in this map")
        for d in self.drones:
            paths = d.chose_path(paths, self.path_finder)
        turnes: int = 1
        while not all(drone.finished for drone in self.drones):
            for drone in self.drones:
                drone.move(False)
            self._reset_connections(self.drones)
            print()
            if all(drone.finished for drone in self.drones):
                break
            turnes += 1
