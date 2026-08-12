from parsing import Parser
# from engine import Run
from simulation import Simulation


def main():
    config_path = "maps/hard/01_maze_nightmare.txt"


    try:
        pars_data = Parser(config_path=config_path)
        sim = Simulation(pars_data.get_data())
        print("connection \n -------------------\n", sim.get_map("connection"))
        print("\n\nzones \n -------------------\n", sim.get_map("zones"))
        print("\n\ngraph \n -------------------\n", sim.get_map("graph"))

    except ValueError as e:
        print(e)


if __name__ == "__main__":
    main()

