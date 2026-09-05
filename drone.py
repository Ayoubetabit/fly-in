from zone_factory import Zone
from time import sleep

class Drone:
    COLORS = {
                "black": "\033[30m",
                "red": "\033[31m",
                "green": "\033[32m",
                "yellow": "\033[33m",
                "blue": "\033[34m",
                "magenta": "\033[35m",
                "cyan": "\033[36m",
                "white": "\033[37m",
            }
    RESET = "\033[0m"
    def __init__(self, drone_id: int, zones: list[Zone], graph)->None:
        self.zones = zones
        self.graph = graph
        self.id = drone_id
        self.chosen_path = []
        self.current_zone = [zone.name for zone in zones.values() if zone.prefix == "start_hub"][0]
        self.current_link = None
        self.restricted_link = None
        self.visited = [zone.name for zone in zones.values()  if zone.prefix == "start_hub"][0]
        self.finished = False

    def colorize(self, color: str, text: str) -> str:
        return f"{self.COLORS.get(color, '')}{text}{self.RESET}"


    def get_next_zone(self):
        next_zone = ""
        for i, node in enumerate(self.chosen_path[0]):
            zone = node[0]
            if i == len(self.chosen_path[0]) - 1:
                break
            if zone == self.current_zone:
                next_zone = self.chosen_path[0][i + 1]
        if not next_zone:
            return None
        for c in self.graph[self.current_zone]:
            if c.zone_a == self.current_zone or c.zone_b == self.current_zone:
                if c.zone_b == next_zone[0] or c.zone_a == next_zone[0]:
                    return (next_zone, c)

        return None

    def chose_path(self, paths):
        paths.sort(key=lambda p: p[1])
        if not paths:
            return paths
        first_cost = paths[0][1]
        end = 0
        while end < len(paths) and paths[end][1] == first_cost:
            end += 1
        paths[:end] = sorted(
            paths[:end],
            key=lambda p: sum(self.zones[zone[0]].zone == "priority" for zone in p[0])
        )
        self.chosen_path = paths[0]
        paths[0][1] = paths[0][1] + 1
        return paths

    def move(self):
        # sleep(0.2)
        if self.restricted_link:
            if self.restricted_link.zone_a == self.current_zone:
                detected_zone = self.restricted_link.zone_b
            elif self.restricted_link.zone_b == self.current_zone:
                detected_zone = self.restricted_link.zone_a
            if self.zones[detected_zone].capacity < self.zones[detected_zone].max_drones:
                # print(self.id, "}>", self.restricted_link.capacity)
                self.restricted_link.capacity -= 1
                self.restricted_link = None
                self.zones[detected_zone].capacity += 1
                self.current_zone = detected_zone
                if self.zones[detected_zone].prefix == "end_hub":
                    self.finished = True
                print(f"D{self.id}-{detected_zone}", end=" ")
                return (1)
            print(f"D{self.id}-{self.current_zone}-{detected_zone}", end=" ")
            return (0)
        else:
            next_element = self.get_next_zone()
            if next_element:
                detected_zone, connection = next_element
                # print("->", connection.capacity) 
                if self.zones[detected_zone[0]].zone == "restricted" and\
                    self.zones[detected_zone[0]].capacity < self.zones[detected_zone[0]].max_drones:
                    if self.current_link:
                        self.current_link.capacity -= 1
                        self.current_link = 0
                    if connection.capacity >= connection.max_capacity:
                        # print(f"D{self.id}-{self.current_zone}", end=" ")
                        return (0)
                    connection.capacity += 1
                    self.restricted_link = connection
                    self.zones[self.current_zone].capacity -= 1
                    print(f"D{self.id}-{self.current_zone}-{detected_zone[0]}", end=" ")
                    return (0)

                if self.zones[detected_zone[0]].capacity < self.zones[detected_zone[0]].max_drones \
                    and connection.capacity < connection.max_capacity:
                    self.zones[self.current_zone].capacity -= 1
                    self.zones[detected_zone[0]].capacity += 1
                    if self.current_link:
                        self.current_link.capacity -= 1
                    connection.capacity += 1
                    self.current_link = connection
                    print(f"D{self.id}-{detected_zone[0]}", end=" ")
                    self.current_zone = detected_zone[0]
                    if self.zones[detected_zone[0]].prefix == "end_hub":
                        self.current_link.capacity -= 1
                        self.finished = True
                    return (1)
        # if not (self.finished or self.zones[self.current_zone].prefix == "start_hub"):
            # print(f"D{self.id}-{self.current_zone}", end=" ")
        return (0)
