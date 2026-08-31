from parsing import Parser
# from engine import Run
from simulation import Simulation


def main():
    #Challenger
    config_path = "maps/challenger/01_the_impossible_dream.txt"

    #Custom
    # config_path = "maps/custom/custom_map_1.txt"
    # config_path = "maps/custom/custom_map_2.txt"

    #Easy
    # config_path = "maps/easy/01_linear_path.txt"
    # config_path = "maps/easy/02_simple_fork.txt"
    # config_path = "maps/easy/03_basic_capacity.txt"

    #Medium
    # config_path = "maps/medium/01_dead_end_trap.txt"
    # config_path = "maps/medium/02_circular_loop.txt"
    # config_path = "maps/medium/03_priority_puzzle.txt"

    #Hard
    # config_path = "maps/hard/01_maze_nightmare.txt"
    # config_path = "maps/hard/02_capacity_hell.txt"
    # config_path = "maps/hard/03_ultimate_challenge.txt"

    try:
        pars_data = Parser(config_path=config_path)
        sim = Simulation(pars_data.get_data())

        sim.run()

    except ValueError as e:
        print(e)


if __name__ == "__main__":
    main()

