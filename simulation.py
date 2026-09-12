from typing import Any
from zone_factory import Zone, ZoneFactory
from connection import Connection
from map_builder import Map
from drone import Drone
from path_manager import PathsProvider
from copy import copy
from time import sleep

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
        drones (list[Drone]): Collection of drones participating
            in the simulation.
        map (Map): Map object containing grph, zones and connections.
        path_finder (PathsProvider): PathsProvider object to get the
            list of shortest paths.
    """
    def __init__(self, data: dict[str, Any]) -> None:
        self.data: dict[str, Any] = data
        self.zones: dict[str, Zone] = self._create_zones()
        self.connections: list[Connection] = self._create_connections()
        self.map: Map = Map()
        self.graph: dict[str, list[Connection]] = \
            self._get_map(self.zones, self.connections)
        self.nb_drones = self.data["nb_drones"]
        self.path_finder: PathsProvider = PathsProvider(
            self.graph, self.zones, self.connections
        )
        self.drones: list[Drone] = self._create_drones()

    def _create_drones(self) -> list[Drone]:
        return [
            Drone(i + 1, self.zones, self.graph)
            for i in range(self.nb_drones)
        ]

    def _create_zones(self) -> dict[str, Zone]:
        return {
            zone["name"]: ZoneFactory().create(zone)
            for zone in self.data["zones"]
        }

    def _create_connections(self) -> list[Connection]:
        return [Connection(con) for con in self.data["connections"]]

    def _get_map(self, zones, connection) -> dict[str, list[Connection]]:
        return self.map._build_graph(zones, connection)
    
    def pre_simulation(self, paths: list[list[Any]]) -> list[list[Any]]:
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
                nd.restricted_link = None
                nd.finished = False
                drones.append(nd)

            for d in drones:
                tmp_paths = d.chose_path(tmp_paths, self.path_finder)

            turnes = 1
            while not all(d.finished for d in drones):
                for d in drones:
                    d.move(fake=True)
                if all(d.finished for d in drones):
                    break
                turnes += 1
            if best_turns is None or turnes < best_turns:
                best_turns = turnes
                best_paths = i + 1
            elif turnes == best_turns:
                if i == 0:
                    best_paths = i + 1
                    continue
                new_prio = sum(
                    self.zones[z[0]].zone == "priority" for z in paths[i][0]
                )
                prev_prio = sum(
                    self.zones[z[0]].zone == "priority" for z in paths[i - 1][0]
                )
                if new_prio >= prev_prio:
                    best_paths = i + 1
                else:
                    break
            else:
                break

        return paths[:best_paths]


    def run(self) -> None:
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
            raise ValueError("Unavailable paths in this map")
        for d in self.drones:
            paths = d.chose_path(paths, self.path_finder)
        turnes: int = 1
        while not all(drone.finished for drone in self.drones):
            for drone in self.drones:
                drone.move(False)
            print()
            if all(drone.finished for drone in self.drones):
                break
            turnes += 1
        print(turnes)
