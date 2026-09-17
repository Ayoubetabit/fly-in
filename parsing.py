from typing import Any, TextIO


class Parser:
    """
    Parses and validates the drone simulation configuration file.

    The parser recognizes the supported zone and connection prefixes,
    validates zone types and metadata, and stores the parsed
    configuration in a structured dictionary used by the simulation.

    Attributes:
        config_path (str): Path to the configuration file.
        data (dict[str, Any]): Parsed configuration data.
        zones_data (tuple[list[str], list[tuple[str, str]]]): Running
            record of already-declared zone names and coordinates,
            used to detect duplicates while parsing.

    Class Attributes:
        PREFIXES (set[str]): Valid configuration element prefixes.
        VALID_ZONE_TYPES (set[str]): Supported zone types.
        ZONE_META_KEYS (set[str]): Valid metadata keys for zones.
        CONNECTION_META_KEYS (set[str]): Valid metadata keys for
            connections.
    """

    PREFIXES: set[str] = {"start_hub", "end_hub", "hub", "connection"}
    VALID_ZONE_TYPES: set[str] = {
        "restricted", "priority", "normal", "blocked",
    }
    ZONE_META_KEYS: set[str] = {"zone", "color", "max_drones"}
    CONNECTION_META_KEYS: set[str] = {"max_link_capacity"}

    def __init__(self, config_path: str) -> None:
        """
        Initialize the parser and immediately parse the config file.

        Args:
            config_path (str): Path to the configuration file to
                read and validate.
        """
        self.config_path: str = config_path
        self.data: dict[str, Any] = {
            "zones": [],
            "connections": [],
        }
        self.zones_data: tuple[list[Any], list[Any]] = ([], [])
        self.duplicated_data: dict[str, list[Any]] = {
            "prefixes": [],
            "connections": []
        }
        try:
            with open(self.config_path) as f:
                if f.read().strip() == "":
                    raise ValueError("The configuration file is empty.")
                f.seek(0)
                self.read_config(f)
        except FileNotFoundError:
            raise ValueError("Configuration file not found.")

        except PermissionError:
            raise ValueError(
                "Permission denied when reading configuration file."
            )

        except IsADirectoryError:
            raise ValueError("The configuration path is a directory.")

        except OSError as e:
            raise ValueError(f"Unable to read configuration file: {e}")

    def read_config(self, file: TextIO) -> None:
        """
        Read the configuration file line by line and process each one.

        Blank lines and comments (starting with '#') are ignored and
        do not count toward the valid line count used to identify the
        first (nb_drones) line.

        Args:
            file (TextIO): Open file handle to read lines from.

        Raises:
            ValueError: If the file contains fewer than two zones,
                no connections, no start_hub, or no end_hub.
        """
        valid_line_count: int = 0
        for idx, line in enumerate(file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            valid_line_count += 1
            try:
                detecte_comment: int = line.index("#")
                line = line[:detecte_comment].strip()

            except ValueError:
                pass
            self.is_valid_line(line, idx, valid_line_count)
            self.read_line(line, valid_line_count, idx)
        if len(self.data["zones"]) <= 1:
            raise ValueError(
                "Invalid map, "
                "the map need to contain at least two zone "
                "(start_hub - end_hub)."
            )
        if len(self.data["connections"]) < 1:
            raise ValueError(
                "Invalid map, "
                "the map need to contain at least one connection."
            )
        if not any(z["prefix"] == "start_hub" for z in self.data["zones"]):
            raise ValueError(
                "The map doesn't contain any start zone (start_hub)."
            )
        if not any(z["prefix"] == "start_hub" for z in self.data["zones"]):
            raise ValueError(
                "The map doesn't contain any start zone (start_hub)."
            )
        if not any(z["prefix"] == "end_hub" for z in self.data["zones"]):
            raise ValueError("The map doesn't contain any end zone (end_hub).")

    def is_valid_line(
            self,
            line: str,
            idx: int,
            valid_line_count: int,
            ) -> None:
        """
        Validate the basic structure of a single configuration line.

        Args:
            line (str): The stripped line content.
            idx (int): Line number in the file, used for error
                messages.
            valid_line_count (int): Position of this line among
                non-blank, non-comment lines (1 for the first one).
        Raises:
            ValueError: If the line has no ':' separator, if the
                first line does not define nb_drones as an integer,
                or if the line's prefix is not one of PREFIXES.
        """

        splited: list[str] = line.split(":", 1)
        prefix: str = splited[0].lower()
        if prefix and prefix[-1] not in ("s", "b", "n"):
            raise ValueError(f"line {idx}: has invalid line format.")
        prefix = splited[0].strip()
        if len(splited) < 2:
            raise ValueError(f"line {idx}: has invalid line format.")

        if valid_line_count == 1:
            if prefix != "nb_drones":
                raise ValueError(
                    f"line {idx}: first line must contain nbr of drones."
                )
            try:
                nb_drones: int = int(splited[1].strip())
            except ValueError:
                raise ValueError(
                    f"line {idx}: nb_drones value must contain a "
                    "positive integer."
                )
            if not (nb_drones >= 1):
                raise ValueError(
                    f"line {idx}: nb_drones value must contain a "
                    "positive integer."
                )
            self.duplicated_data["prefixes"].append(prefix)
        else:
            if (
                prefix in ("nb_drones", "start_hub", "end_hub")
                and prefix in self.duplicated_data["prefixes"]
            ):
                raise ValueError(
                    f"line {idx}: duplicat prefix, map must"
                    " containe one of required prefixes"
                    "(nb_drones, start_hub, end_hub)."
                )
            if prefix == "nb_drones":
                raise ValueError(
                    f"line {idx}: the line nb_drones must"
                    " be in the fisrt valide line on the config."
                )
            if prefix not in self.PREFIXES:
                raise ValueError(
                    f"line {idx}: dosent contain any allowed prefix."
                )
            if (prefix in ("nb_drones", "start_hub", "end_hub")):
                self.duplicated_data["prefixes"].append(prefix)

    def validate_meta_data_zone(
            self,
            meta_data: list[str],
            idx: int,
            ) -> dict[str, str]:
        """
        Parse and validate the metadata block of a zone line.

        Args:
            meta_data (list[str]): Tokens making up the metadata
                block, e.g. ["[zone=restricted", "color=red]"].
            idx (int): Line number, used for error messages.

        Returns:
            dict[str, str]: Mapping of metadata key to raw string
            value (e.g. {"zone": "restricted", "color": "red"}).

        Raises:
            ValueError: If the metadata block is malformed, uses an
                unknown key, has an invalid zone type or max_drones
                value, or repeats the same key twice.
        """
        meta_data_result: dict[str, str] = {}
        meta_line: str = " ".join(meta_data)
        if not (
            meta_line.strip().startswith("[")
            and meta_line.strip()[-1] == "]"
        ):
            raise ValueError(
                f"line {idx}: invalid meta data, "
                "mata data must be enter Square Brackets ([, ])."
            )

        meta_line = meta_line.strip()
        splited_meta_data: list[str] = (
            meta_line[1:len(meta_line) - 1].strip().split()
        )
        if len(splited_meta_data) < 1:
            raise ValueError(
                f"line {idx}: invalid meta data, "
                "mata data must have this pattern [type=value]."
            )
        for e in splited_meta_data:
            e = e.strip()
            splited_e: list[str] = e.split("=", 1)
            if len(splited_e) != 2 or not splited_e[1]:
                raise ValueError(
                    f"line {idx}: invalid meta data, "
                    "mata data must have this pattern [type=value]."
                )

            if not splited_e[0] in self.ZONE_META_KEYS:
                raise ValueError(
                    f"line {idx}: invalid meta data type, "
                    "allowed meta data types are (color, zone, "
                    "max_drones)."
                )

            if (
                splited_e[0] == "zone"
                and splited_e[1].strip() not in self.VALID_ZONE_TYPES
            ):
                raise ValueError(
                    f"line {idx}: invalid meta data zone, "
                    "allowed meta data zones are (restricted, "
                    "priority, normal, blocked)."
                )

            if (
                splited_e[0] == "max_drones"
            ):
                try:
                    if int(splited_e[1].strip()) <= 0:
                        raise ValueError()
                except ValueError:
                    raise ValueError(
                            f"line {idx}: invalid meta data, "
                            "value of max_drones must be an integer"
                            " greater than zero."
                        )

            if splited_e[0].strip() in meta_data_result.keys():
                raise ValueError(
                    f"line {idx}: invalid meta data, "
                    "duplicate meta data types detected."
                )

            meta_data_result[splited_e[0].strip().lower()] = (
                splited_e[1].strip().lower()
            )
        return meta_data_result

    def validate_zone(self, line: str, idx: int) -> dict[str, Any]:
        """
        Parse and validate a hub / start_hub / end_hub zone line.

        Args:
            line (str): The full zone line, including its prefix.
            idx (int): Line number, used for error messages.

        Returns:
            dict[str, Any]: The parsed zone, with its prefix, name,
            coordinates, zone type, color, and max_drones capacity.

        Raises:
            ValueError: If the line format is invalid, the zone name
                contains dashes or already exists, the coordinates
                are not numbers or are already used by another zone.
        """
        prefix: str = line.split(":")[0].strip()
        meta: dict[str, str] = {}
        line_data: str = ":".join(line.split(":")[1:])
        splited_line: list[str] = line_data.split()
        if len(splited_line) < 3:
            raise ValueError(f"line {idx}: Invalid line format.")
        name: str = splited_line[0].strip()
        x: str = splited_line[1].strip()
        y: str = splited_line[2].strip()
        if name.find("-") != -1:
            raise ValueError(
                f"line {idx}: Invalid zone name, "
                "zone name must not contain dashes."
            )
        if name in self.zones_data[0]:
            raise ValueError(
                f"line {idx}: Invalid zone name, "
                "this zone name already exist."
            )

        try:
            int(x)
            int(y)
        except ValueError:
            raise ValueError(
                f"line {idx}: Invalid coordinates, "
                "coordinates (x-y) must be numbers."
            )

        if (x, y) in self.zones_data[1]:
            raise ValueError(
                f"line {idx}: Invalid coordinates, "
                "coordinates already given to another zone."
            )

        if len(splited_line) > 3:
            meta = self.validate_meta_data_zone(splited_line[3:], idx)

        self.zones_data[0].append(name)
        self.zones_data[1].append((x, y))
        return {
            "prefix": prefix.lower(),
            "name": name,
            "x": int(x),
            "y": int(y),
            "zone_type": meta.get("zone", "normal").lower(),
            "color": meta.get("color", "white").lower(),
            "max_drones": int(meta.get("max_drones", "1")),
        }

    def validate_meta_data_connection(
            self,
            meta_data: list[str],
            idx: int,
            ) -> dict[str, str]:
        """
        Parse and validate the metadata block of a connection line.

        Args:
            meta_data (list[str]): Tokens making up the metadata
                block, e.g. ["[max_link_capacity=2]"].
            idx (int): Line number, used for error messages.

        Returns:
            dict[str, str]: Mapping containing "max_link_capacity"
            when present.

        Raises:
            ValueError: If the metadata block is malformed or the
                max_link_capacity value is not a positive integer.
        """
        meta_data_result: dict[str, str] = {}
        meta_line: str = " ".join(meta_data)
        if not (
            meta_line.strip().startswith("[")
            and meta_line.strip()[-1] == "]"
        ):
            raise ValueError(
                f"line {idx}: invalid meta data, "
                "mata data must be enter Square Brackets ([, ])."
            )
        meta_data_text: list[str] = (
            meta_line[1:len(meta_line) - 1].strip().split("=")
        )
        if (
            len(meta_data_text) != 2
            or meta_data_text[0].strip() != "max_link_capacity"
            or meta_line[1:len(meta_line) - 1].strip().count(" ") > 0
        ):
            raise ValueError(
                f"line {idx}: invalid meta data, "
                "meta data pattern must be like this "
                "[max_link_capacity=integer]."
            )
        try:
            if int(meta_data_text[1].strip()) <= 0:
                raise ValueError()
        except ValueError:
            raise ValueError(
                f"line {idx}: invalid meta data, "
                "value of max_link_capacity must be an integer"
                " greater than zero."
            )

        meta_data_result[meta_data_text[0].strip().lower()] = (
            meta_data_text[1].strip().lower()
        )

        return meta_data_result

    def validate_connection(self, line: str, idx: int) -> dict[str, Any]:
        """
        Parse and validate a connection line.

        Args:
            line (str): The full connection line, including its
                prefix.
            idx (int): Line number, used for error messages.

        Returns:
            dict[str, Any]: The parsed connection, with the two
            connected zone names and its max_link_capacity.

        Raises:
            ValueError: If the line format is invalid, the connection
                does not have exactly two dash-separated zone names,
                or either zone name is undeclared.
        """
        meta: dict[str, str] = {}
        line_data: str = ":".join(line.split(":")[1:])
        splited_line: list[str] = line_data.split()
        if len(splited_line) < 1:
            raise ValueError(f"line {idx}: Invalid line format.")
        connection_zones: str = splited_line[0].strip()
        if (
            connection_zones.count("-") != 1
            or len(connection_zones.split("-")) != 2
        ):
            raise ValueError(
                f"line {idx}: Invalid connection. "
                "connection must be dash between two zones."
            )
        a: str = connection_zones.split("-")[0].strip()
        b: str = connection_zones.split("-")[1].strip()
        if a not in self.zones_data[0] or b not in self.zones_data[0]:
            raise ValueError(
                f"line {idx}: Invalid connection. "
                "connection must be between two existing zones."
            )
        if (a, b) in self.duplicated_data["connections"]:
            raise ValueError(
                f"line {idx}: Invalid connection. "
                "the same connection must not appear more than once."
            )
        elif (b, a) in self.duplicated_data["connections"]:
            raise ValueError(
                f"line {idx}: Invalid connection. "
                "the same connection must not appear more than once."
            )

        self.duplicated_data["connections"].append((a, b))
        if len(splited_line) > 1:
            meta = self.validate_meta_data_connection(
                splited_line[1:], idx
            )
        return {
            "zone_a": a,
            "zone_b": b,
            "max_link_capacity": int(meta.get("max_link_capacity", "1")),
        }

    def read_line(
            self,
            line: str,
            valid_line_count: int,
            idx: int,
            ) -> None:
        """
        Dispatch a validated line to the right handler and store it.

        For the first line, records nb_drones. For zone lines (hub,
        start_hub, end_hub), parses and appends a zone. For connection
        lines, parses and appends a connection.

        Args:
            line (str): The stripped line content.
            valid_line_count (int): Position of this line among
                non-blank, non-comment lines.
            idx (int): Line number, used for error messages.

        Raises:
            ValueError: If the value after the prefix does not start
                with a space.
        """
        splited: list[str] = line.split(":", 1)
        self.prefixe: str = splited[0].strip().lower()
        if not splited[1].startswith(" "):
            raise ValueError(
                f"line {idx}: Invalid line format. "
            )
        if valid_line_count == 1:
            self.data[splited[0].strip().lower()] = int(splited[1].strip())
            return
        else:
            if splited[0].strip().lower() in ["hub", "start_hub", "end_hub"]:
                zone_data: dict[str, Any] = self.validate_zone(
                    line.strip(), idx
                )
                self.data["zones"].append(zone_data)
            elif splited[0].strip().lower() == "connection":
                connection_data: dict[str, Any] = self.validate_connection(
                    line.strip(), idx
                )
                self.data["connections"].append(connection_data)

    def get_data(self) -> dict[str, Any]:
        """
        Return the parsed configuration data.

        Returns:
            dict[str, Any]: The full parsed configuration, containing
            nb_drones, zones, and connections.
        """
        return self.data
