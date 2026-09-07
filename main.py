from parsing import Parser
# from engine import Run
from simulation import Simulation
from sys import argv

def main():

    try:
        if len(argv) < 2:
            raise ValueError("Undifined map")
        config_path = argv[1]
        pars_data = Parser(config_path=config_path)
        sim = Simulation(pars_data.get_data())
        sim.run()

    except (ValueError, PermissionError, FileNotFoundError) as e:
        print(e)



if __name__ == "__main__":
    main()
