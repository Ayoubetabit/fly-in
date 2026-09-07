from typing import Any
from zone_factory import Zone, ZoneFactory
from connection import Connection
from map_builder import Map
from drone import Drone
from path_manager import PathsProvider


class Simulation:
    """
    Controls the drone movement simulation.

    The simulation manages drones, their assigned paths, and the
    state of zones and connections during each turn.

    Each turn, the simulation checks available movements, validates
    zone and connection capacities, updates drone positions, and
    continues until all drones reach the destination.

    Attributes:
        drones (list[Drone]): Collection of drones participating
            in the simulation.
        map (Map): Map containing zones and connections.
        turn (int): Current simulation turn number.
    """
    def __init__(self, data: dict[str, Any]) -> None:
        self.data: dict[str, Any] = data
        self.zones: dict[str, Zone] = self._create_zones()
        self.connections: list[Connection] = self._create_connections()
        self.map: Map = Map(data)
        self.graph: dict[str, Connection] = self._get_map()
        self.path_finder: PathsProvider = PathsProvider(
            self.graph, self.zones, self.connections
        )
        self.drones: list[Drone] = self._create_drones()

    def _create_drones(self) -> list[Drone]:
        return [
            Drone(i + 1, self.zones, self.graph)
            for i in range(self.data["nb_drones"])
        ]

    def _create_zones(self) -> dict[str, Zone]:
        return {
            zone["name"]: ZoneFactory().create(zone)
            for zone in self.data["zones"]
        }

    def _create_connections(self) -> list[Connection]:
        return [Connection(con) for con in self.data["connections"]]

    def _get_map(self) -> dict[str, Connection]:
        self.map.build(self.zones, self.connections)
        return self.map.graph

    def run(self) -> None:
        start: Zone = [
            zone for zone in self.zones.values()
            if zone.prefix == "start_hub"
        ][0]
        end: Zone = [
            zone for zone in self.zones.values()
            if zone.prefix == "end_hub"
        ][0]
        paths: list[tuple[list[tuple[str, int]], int]] = (
            self.path_finder.get_shortest_paths(start, end)
        )
        if len(paths) == 0:
            raise ValueError("Unavailable paths in this map")
        paths = paths[:2]
        for d in self.drones:
            paths = d.chose_path(paths)
        turnes: int = 1
        while not all(drone.finished for drone in self.drones):
            for drone in self.drones:
                drone.move()
            print()
            if all(drone.finished for drone in self.drones):
                break
            turnes += 1
        print(turnes)
