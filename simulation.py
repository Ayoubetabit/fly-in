from zone_factory import Zone, ZoneFactory
from connection import Connection
from map_builder import Map
from drone import Drone
from path_manager import PathsProvider
# from time import sleep
# from engine import Engine

class Simulation:
    def __init__(self, data):
        self.data = data
        self.zones: dict[str, Zone] = self._create_zones()
        self.connections: list[Connection] = self._create_connections()
        self.map = Map(data)
        self.graph = self.get_map("graph")
        self.path_finder = PathsProvider(self.graph,
                                    self.zones, self.connections)
        self.drones = self._create_drones()
  
    def _create_drones(self):
        return [Drone(i + 1, self.zones, self.graph) for i in range(self.data["nb_drones"])]


    def _create_zones(self) -> set[Zone]:

        return {zone["name"]: ZoneFactory().create(zone) for zone in self.data["zones"]}
            

    def _create_connections(self) -> list[Connection]:
        return [Connection(con) for con in self.data["connections"]]

    def get_map(self, type: str):
        self.map.build(self.zones, self.connections)
        if type == "map":
            return self.map
        if type == "zones":
            return self.map.zones
        if type == "connection":
            return self.map.connections
        if type == "graph":
            return self.map.graph

    def simulation_end(self):
        return all(zone.prefix == "end_hub" for zone in self.zones)


    def run(self):
        start = [zone for zone in self.zones.values() if zone.prefix == "start_hub"][0]
        end = [zone for zone in self.zones.values() if zone.prefix == "end_hub"][0]
        paths = self.path_finder.get_shortest_paths(start, end)
        paths = paths[:2]
        if len(paths) == 0:
            raise ValueError("unavailable paths")
        # engine = Engine(self.drones, paths)
        for d in self.drones:
            paths = d.chose_path(paths)

        turnes = 1
        while not all(drone.finished for drone in self.drones):
            print(f"T[{turnes}]", end=" ")
            for drone in self.drones:
                if not drone.finished:
                    drone.move()
            # sleep(1)
            print()
            turnes += 1
