from parsing import Parser
from simulation import Simulation
from sys import argv


class Main:
    """
    Entry point for the Fly-in drone simulation.
    Reads the map file path from the command line, parses it into
    zones and connections, builds the Simulation, and runs it.
    Configuration errors (missing or extra argument, invalid map
    file) are caught and printed instead of crashing the program.
    """

    def __init__(self) -> None:
        """
        Validate the command-line arguments and run the simulation.
        Expects exactly one argument: the path to the map
        configuration file. Any ValueError raised while validating
        the arguments, parsing the map, or running the simulation is
        caught and printed instead of propagating.
        """
        try:
            if len(argv) < 2:
                raise ValueError("Undifined map")
            if len(argv) > 2:
                raise ValueError(
                    "program accept one argument (config path)."
                )
            config_path: str = argv[1]
            pars_data: Parser = Parser(config_path=config_path)
            sim: Simulation = Simulation(pars_data.get_data())
            sim.run()

        except ValueError as e:
            print(e)
        except KeyboardInterrupt:
            print("User interrupted the simulation")
        except Exception as e:
            print(f"Error: {e.__class__.__name__}: {e}")


if __name__ == "__main__":
    main = Main()
