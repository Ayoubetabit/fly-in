
class Parser:
    def __init__(self, config_path: str):
        self.config_path: str = config_path
        self.prefixes:list[str] = ["start_hub", "end_hub", "hub", "connection"]
        self.data:dict = {}
        with open(self.config_path) as f:
            self.read_config(f)
    
    def read_config(self, file: int):
        valid_line_count = 0
        for idx, line in enumerate(file):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            valid_line_count += 1
            self.is_valid_line(line, idx, valid_line_count)
            self.read_line(line, valid_line_count)
        print(self.data)

    def is_valid_line(self, line: str, idx: int, valid_line_count: int):
        splited: list[str] = line.split(":", 1)
        if len(splited) < 2:
            raise ValueError(f"line {idx}: has invalid line format")

        if valid_line_count == 1:
            if splited[0].strip().lower() != "nb_drones":
                raise ValueError(f"line {idx}: first line must contain nbr of drones")
            if not splited[1].strip().isdigit():
                raise ValueError(f"line {idx}: first line must contain nbr of drones")
        else:
            if splited[0].strip().lower() not in self.prefixes:
                raise ValueError(f"line {idx}: dosent contain any allowed prefix")

    def valid_meta_data(self, string: str):
        meta_data = {}
        meta_data_types = ["zone", "color", "max_drones"]

        if string.count("[") > 1 or string.count("]") > 1:
            raise ValueError("Invalid meta data pattern")

        if string.count("[") != string.count("]"):
            raise ValueError("Invalid meta data pattern")

        string = string[:len(string) - 1].strip()
        string = string[1:].strip()

        parts = string.split()

        if len(parts) > 3:
            raise ValueError("Invalid meta data pattern")

        if not all(e.count("=") == 1 for e in parts):
            raise ValueError("Invalid meta data pattern")

        if not all(e.split("=")[0] in meta_data_types for e in parts):
            raise ValueError("Invalid meta data attribute")

        for e in parts:
            key, value = e.split("=")

            if key in meta_data:
                raise ValueError("duplicate attributes")

            meta_data[key] = value

        return meta_data
        

    def valid_zone(self, string: str):
        zone_data = {}
        splited = string.split(" ", 2)
        meta_data = splited[2:]
        if not splited[1].strip().isdigit():
            raise ValueError("invalid cordinat (x)")
        if not meta_data[0].split("[")[0].strip().isdigit():
            raise ValueError("invalid cordinat (y)")
        if splited[0].strip().find("-") == 0:
            raise ValueError("invalid zone name")
        try:
            zone_data["x"] = int(splited[1].strip())
            zone_data["y"] = int(meta_data[0].split("[")[0].strip())
            zone_data["name"] = splited[0].strip()
        except ValueError as e:
            print(f"\t\tvalid_zone--->{e}")
        zone_data["meta_data"] = self.valid_meta_data(string[string.index("[") - 1:].strip())
        return (zone_data)

    def valid_connection(self, string: str):
        pass

    def read_line(self, line: str, valid_line_count: int):
        splited: list[str] = line.split(":", 1)
        self.prefixe = splited[0].strip().lower()
        if valid_line_count == 1:
            self.data[splited[0].strip()] = int(splited[1].strip())
            return
        else:
            if splited[0].strip().lower() in ["hub", "start_hub", "end_hub"]:
                self.data[splited[0].strip().lower()] = self.valid_zone(splited[1].strip().lower(),)
            elif splited[0].strip().lower() == "connection":
                self.data["connection"] = self.valid_connection(splited[1].strip().lower())
    

            

