*This project has been created as part of the 42 curriculum by atabit.*

# Fly-in

## Description


Fly-in is a drone routing simulator. It parses a text-based map describing a
network of connected zones (hubs), then computes and simulates the fastest
way to move a fleet of drones from a start zone to an end zone, turn by
turn, while respecting zone types, occupancy limits, and connection
capacities.

- Goal: route all drones from `start_hub` to `end_hub` in the fewest possible
  simulation turns while respecting every movement/occupancy constraint.
- Overview: The simulation assigns paths to drones and manages movement while respecting zone occupancy limits, connection capacities, and zone types, with the goal of delivering all drones to the end zone in as few turns as possible.

## Instructions


### Requirements

- Python 3.10+
- flake8 && mypy for linting

### Installation

```bash
make install
```

### Running the simulation

```bash
make run FILE=path/to/map_file
```

```bash
python3 main.py path/to/map_file
```

### Debugging

```bash
make debug FILE=path/to/map_file
```

### Linting

```bash
make lint
```

### Cleaning

```bash
make clean
```

## Algorithm Choices and Implementation Strategy


- Graph representation: `A dictionary where each zone name is a key and its value is an adjacency list containing its connections.`


- Pathfinding algorithm: `Dijkstra variant, custom cost function
  accounting for normal/restricted/priority zone costs`


- Multi-drone scheduling: `on each turn call the method move from drone that make the drone move according to the graph rules respecting zones and connections capacities, and avoid conflicts/deadlocks`


- Capacity handling: `each drone go through zone i increast the capacity of connection between her targeted zone and current zone and also the capaity of the targeted zone itself`


- Complexity: `The graph is represented using an adjacency list, requiring
  O(V + E) space. Dijkstra's algorithm uses a binary min-heap and has a
  complexity of approximately O(E log V).`


- Caching/recalculation: `use the method get_shortest_paths from the class PathsProvider to get list of paths using dijkstra algorithm inside it, after sort the list of paths to get the shortest paths on the top`

## Visual Representation


- Type: `colored terminal output`
- What it shows: `drone positions, current zone after the move or the current connection if the targeted zone is restricted`

### How it enhances user experience

- **Zone-type color coding**: each zone is displayed using the color defined
  in the map file (or a default), so `normal`, `restricted`, `priority`, and
  `blocked` zones are visually distinguishable at a glance instead of having
  to cross-reference the map file.
- **Per-turn readability**: each simulation turn is printed on its own line,
  with only the drones that actually moved shown (`D<ID>-<zone>` or
  `D<ID>-<connection>`), making it easy to follow the fleet's progress
  turn by turn without scanning idle drones.
- **In-transit tracking**: drones traveling toward a `restricted` zone are
  shown attached to the connection name rather than a zone, so it's clear
  at a glance which drones are still mid-flight versus which have landed.

## Example

### Input (`example_map.txt`)

```
nb_drones: 4

start_hub: start 0 0 [color=green]
hub: bottleneck 1 0 [color=orange max_drones=2]
hub: wide_area 2 0 [color=blue max_drones=3]
end_hub: goal 3 0 [color=red]

connection: start-bottleneck [max_link_capacity=4]
connection: bottleneck-wide_area [max_link_capacity=4]
connection: wide_area-goal [max_link_capacity=4]
```

### Output

```
D1-bottleneck D2-bottleneck 
D1-wide_area D2-wide_area D3-bottleneck D4-bottleneck 
D1-goal D2-goal D3-wide_area D4-wide_area 
D3-goal D4-goal
```


## Resources


- `Dijkstra's algorithm : https://coddy.tech/visualize/fr/graphs/dijkstras-algorithm`
- `Graph representation : https://www.geeksforgeeks.org/dsa/graph-and-its-representations/`

### AI Usage


- `Used AI to help writing this README.md pattern and i add the spesific and required rules.`
- `Used AI to help write the right type annotations according to mypy rules.`
- `Used AI to get help in the parsing phase to get and use some python functions to shrink the code`