from zone_factory import Zone, ZoneFactory
from connection import Connection
from map_builder import Map
from drone import Drone
import heapq

class Simulation:
    def __init__(self, data):
        self.data = data
        self.zones: list[Zone] = self._create_zones()
        self.connections: list[Connection] = self._create_connections()
        self.map = Map(data)
        self.drones = self._create_drones()
        print("--------------------------")
        for drone in self.drones:
            print(drone.id, drone.current_zone)
        print("--------------------------")

    def _create_drones(self):
        return [Drone(i, self.zones) for i in range(self.data["nb_drones"])]


    def _create_zones(self) -> set[Zone]:
        return [ZoneFactory().create(zone) for zone in self.data["zones"]]
            

    def _create_connections(self) -> list[Connection]:
        return [Connection(con) for con in self.data["connections"]]

    def get_zone_by_name(self, name: str):
        for zone in self.zones:
            if zone.name == name:
                return (zone)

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
        while not self.simulation_end():
            pass


# class Dijkstra:
#     def __init__(self, graph, zones, connections):
#         self.zones = zones
#         self.connections = connections
#         self.graph = graph

#     def get_shortest_path(self):
        
