from parsing import Parser

def main():
    config_path = "maps/easy/01_linear_path.txt"


    try:
        Parser(config_path=config_path)
    except ValueError as e:
        print(e)


if __name__ == "__main__":
    main()

