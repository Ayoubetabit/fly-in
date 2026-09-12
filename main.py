from parsing import Parser
from simulation import Simulation
from sys import argv


class Main:
    def __init__(self) -> None:

        try:
            if len(argv) < 2:
                raise ValueError("Undifined map")
            if len(argv) > 2:
                raise ValueError("program accept one argument (config path).")
            config_path: str = argv[1]
            pars_data: Parser = Parser(config_path=config_path)
            sim: Simulation = Simulation(pars_data.get_data())
            sim.run()

        except ValueError as e:
            print(e)


if __name__ == "__main__":
    main = Main()
