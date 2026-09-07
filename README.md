*This project has been created as part of the 42 curriculum by atabit*

# Fly-in

## Description

<!-- Present the project clearly: what problem it solves, and a brief overview. -->

Fly-in is a drone routing simulator. It parses a text-based map describing a
network of connected zones (hubs), then computes and simulates the fastest
way to move a fleet of drones from a start zone to an end zone, turn by
turn, while respecting zone types, occupancy limits, and connection
capacities.

- Goal: route all drones from `start_hub` to `end_hub` in the fewest possible
  simulation turns while respecting every movement/occupancy constraint.
- Overview: `<one or two sentences on your overall approach — e.g. graph
  built from the parsed file, pathfinding algorithm used, turn-by-turn
  scheduler that resolves conflicts and capacities>`

## Instructions

<!-- Compilation, installation, and/or execution details. -->

### Requirements

- Python 3.10+
- `<list any dependencies here, or "No external dependencies">`

### Installation

```bash
make install
```

### Running the simulation

```bash
make run
```

<!-- Adjust below to match how your program actually takes its arguments -->
```bash
python3 main.py <path/to/map_file>
```

### Debugging

```bash
make debug
```

### Linting

```bash
make lint
make lint-strict   # optional, stricter mypy checks
```

### Cleaning

```bash
make clean
```

## Algorithm Choices and Implementation Strategy

<!-- Required section: detail your algorithm choices and implementation strategy. -->

- Graph representation: `<how zones/connections are modeled as objects>`
- Pathfinding algorithm: `<e.g. BFS/Dijkstra variant, custom cost function
  accounting for normal/restricted/priority zone costs>`
- Multi-drone scheduling: `<how you distribute drones across paths, handle
  waiting, and avoid conflicts/deadlocks>`
- Capacity handling: `<how max_drones and max_link_capacity are enforced
  turn by turn>`
- Complexity: `<time/space complexity of your algorithm, e.g. O(...)>`
- Caching/recalculation: `<do you recompute paths every turn or cache them?>`

## Visual Representation

<!-- Required section: document your visual feedback and how it helps the user. -->

- Type: `<colored terminal output / graphical interface / both>`
- What it shows: `<drone positions, zone states, occupancy, movement over
  turns>`
- Why it helps: `<how this improves understanding of the simulation>`

## Example

<!-- Required section: example input and expected output. -->

### Input (`example_map.txt`)

```
nb_drones: 5

start_hub: hub 0 0 [color=green]
end_hub: goal 10 10 [color=yellow]
hub: roof1 3 4 [zone=restricted color=red]
hub: roof2 6 2 [zone=normal color=blue]
hub: corridorA 4 3 [zone=priority color=green max_drones=2]
hub: tunnelB 7 4 [zone=normal color=red]
hub: obstacleX 5 5 [zone=blocked color=gray]
connection: hub-roof1
connection: hub-corridorA
connection: roof1-roof2
connection: roof2-goal
connection: corridorA-tunnelB [max_link_capacity=2]
connection: tunnelB-goal
```

### Output

```
D1-roof1 D2-corridorA
D1-roof2 D2-tunnelB
D1-goal D2-goal
```

<!-- Replace with actual output from your own implementation. -->

## Resources

<!-- Classic references related to the topic. -->

- `<e.g. Dijkstra's algorithm / BFS references>`
- `<e.g. Python typing / mypy documentation>`
- `<e.g. flake8 documentation>`

### AI Usage

<!-- Required: describe how AI was used, for which tasks, and on which parts of the project. -->

- `<e.g. Used AI to brainstorm pathfinding approaches for the multi-drone
  scheduling problem; result was discussed with a peer before implementing.>`
- `<e.g. Used AI to help design the parser's error-handling flow; logic was
  rewritten and fully understood before submission.>`
- `<Be specific and honest about scope — this section is expected to reflect
  the AI Instructions chapter of the subject.>`