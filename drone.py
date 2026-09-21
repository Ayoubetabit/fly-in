from typing import Any

from zone_factory import Zone
from connection import Connection
from path_manager import PathsProvider


class Drone:
    """
    Represents a drone moving through the map.

    A drone follows a calculated path from the start zone to the
    destination zone. The drone keeps track of its current position,
    movement state, and the path assigned to it during the simulation.

    Attributes:
        id (int): Unique identifier of the drone.
        zones (dict[str, Zone]): All zones in the map, keyed by name.
        graph (dict[str, list[Connection]]): Adjacency list mapping a
            zone name to its outgoing/incoming connections.
        chosen_path (list[Any]): The path assigned to this drone, as
            returned by chose_path (a [steps, cost] pair).
        current_zone (str): Current zone occupied by the drone.
        current_link (Connection | None): The normal-cost connection
            the drone is currently occupying, if any.
        on_road (bool): On the way to the restricted zone (2-turn)
            connection the drone is currently in transit on, if any.
        finished (bool): Indicates whether the drone reached the goal.
    """

    def __init__(
            self,
            drone_id: int,
            zones: dict[str, Zone],
            graph: dict[str, list[Connection]],
            ) -> None:
        """
        Initialize a drone at the map's start zone.

        Args:
            drone_id (int): Unique identifier assigned to the drone.
            zones (dict[str, Zone]): All zones in the map, keyed by
                name.
            graph (dict[str, list[Connection]]): Adjacency list
                mapping a zone name to its connections.
        """
        self.zones = zones
        self.graph = graph
        self.id = drone_id
        self.chosen_path: list[Any] = []
        self.current_zone: str = [
            zone.name for zone in zones.values()
            if zone.prefix == "start_hub"
        ][0]
        self.current_link: Connection | None = None
        self.on_road: bool = False
        self.finished: bool = False

    def get_next_zone(self) -> tuple[tuple[str, float], Connection] | None:
        """
        Determine the next zone and connection along the chosen path.

        Looks up the drone's current zone in its chosen path to find
        the following step, then finds the connection in the graph
        that links the current zone to that next zone.

        Returns:
            tuple[tuple[str, float], Connection] | None: A pair of
            the next path step (zone name, cost) and the connection
            leading to it, or None if there is no next step or no
            matching connection is found.
        """
        next_zone: tuple[str, float] | None = None
        for i, node in enumerate(self.chosen_path[0]):
            zone: str = node[0]
            if i == len(self.chosen_path[0]) - 1:
                break
            if zone == self.current_zone:
                next_zone = self.chosen_path[0][i + 1]
        if not next_zone:
            return None
        c: Connection
        for c in self.graph[self.current_zone]:
            if c.zone_a == self.current_zone or c.zone_b == self.current_zone:
                if c.zone_b == next_zone[0] or c.zone_a == next_zone[0]:
                    return (next_zone, c)

        return None

    def chose_path(self, paths: list[list[Any]],
                   path_finder: PathsProvider) -> list[list[Any]]:
        """
        Select the best path for this drone among the given options.

        Paths are sorted by cost, then, among paths sharing the
        lowest cost, by how many priority zones they pass through
        (fewer priority-zone visits first). The chosen path's cost is
        then bumped by 1 so the next drone's selection accounts for
        it, and the (possibly re-ordered) list is returned.

        Args:
            paths (list[list[Any]]): Candidate paths, each a
                [steps, cost] pair.

        Returns:
            list[list[Any]]: The same paths, sorted and with the
            chosen path's cost incremented.
        """
        if len(paths) == 1:
            self.chosen_path = paths[0]
            return paths
        first_path: list[Any] = paths[0]
        paths = path_finder.sort_paths(paths)
        if paths[0] is first_path and self.id != 1:
            count: int = 1
            while count < len(paths) and paths[count][1] == paths[0][1]:
                count += 1
            paths[:count] = reversed(paths[:count])
        self.chosen_path = paths[0]
        paths[0][1] = paths[0][1] + 1
        return paths

    def move(self, fake: bool) -> None:
        """
        Advance the drone by one simulation turn.

        Handles three cases: finishing a restricted (2-turn) transit,
        starting a restricted transit or a normal move onto the next
        zone (if capacity allows), or staying in place. Prints the
        drone's movement for this turn when it actually moves.

        Args:
            fake (bool): If True, update state but do not print the
                movement. Used by the pre-simulation.
        """
        if self.on_road:
            if self.current_link:
                detected_zone: str = \
                    self.current_link.get_target_zone(self.current_zone)
                self.on_road = False
                self.current_zone = detected_zone
                if self.zones[detected_zone].prefix == "end_hub":
                    self.finished = True
                if not fake:
                    print(
                        f"D{self.id}-"
                        f"{self.zones[detected_zone].colorized_name}",
                        end=" ",
                    )

        else:
            next_element: tuple[tuple[str, float], Connection] | None = \
                self.get_next_zone()
            if next_element:
                next_step: tuple[str, float]
                connection: Connection
                next_step, connection = next_element
                if (
                    self.zones[next_step[0]].zone == "restricted"
                    and self.zones[next_step[0]].capacity
                    < self.zones[next_step[0]].max_drones
                ):
                    if connection.capacity >= connection.max_capacity:
                        return
                    connection.capacity += 1
                    self.current_link = connection
                    self.on_road = True
                    self.zones[self.current_zone].capacity -= 1
                    self.zones[next_step[0]].capacity += 1
                    if not fake:
                        print(
                            f"D{self.id}-"
                            f"{self.zones[self.current_zone].colorized_name}"
                            f"-{self.zones[next_step[0]].colorized_name}",
                            end=" ",
                        )
                elif (
                    self.zones[next_step[0]].capacity
                    < self.zones[next_step[0]].max_drones
                    and connection.capacity < connection.max_capacity
                ):
                    self.zones[self.current_zone].capacity -= 1
                    self.zones[next_step[0]].capacity += 1
                    connection.capacity += 1
                    self.current_link = connection
                    if not fake:
                        print(
                            f"D{self.id}-"
                            f"{self.zones[next_step[0]].colorized_name}",
                            end=" ",
                        )
                    self.current_zone = next_step[0]
                    if self.zones[next_step[0]].prefix == "end_hub":
                        self.finished = True
