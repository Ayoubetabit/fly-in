from parsing import Parser
# from engine import Run
from simulation import Simulation


def main():
    config_path = "maps/easy/01_linear_path.txt"


    try:
        pars_data = Parser(config_path=config_path)
        sim = Simulation(pars_data.get_data())
        # print("connection \n -------------------\n", sim.get_map("connection"))
        # print("\n\nzones \n -------------------\n", sim.get_map("zones"))
        print("\n\ngraph \n -------------------\n")
        for k, v in  sim.get_map("graph").items():
            print(k, end = "->" )
            for e in v:
                print (e.__dict__)
            print("------------------------")

    except ValueError as e:
        print(e)


if __name__ == "__main__":
    main()

