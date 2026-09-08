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
        self.config_path: str = config_path
        self.data: dict[str, Any] = {
            "zones": [],
            "connections": [],
        }
        with open(self.config_path) as f:
            self.read_config(f)

    def read_config(self, file: TextIO) -> None:
        valid_line_count = 0
        for idx, line in enumerate(file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            valid_line_count += 1
            self.is_valid_line(line, idx, valid_line_count)
            self.read_line(line, valid_line_count, idx)

    def is_valid_line(
            self,
            line: str,
            idx: int,
            valid_line_count: int,
            ) -> None:
        splited: list[str] = line.split(":", 1)
        if len(splited) < 2:
            raise ValueError(f"line {idx}: has invalid line format")

        if valid_line_count == 1:
            if splited[0].strip().lower() != "nb_drones":
                raise ValueError(
                    f"line {idx}: first line must contain nbr of drones"
                )
            if not splited[1].strip().isdigit():
                raise ValueError(
                    f"line {idx}: first line must contain nbr of drones"
                )
        else:
            if splited[0].strip().lower() not in self.PREFIXES:
                raise ValueError(
                    f"line {idx}: dosent contain any allowed prefix"
                )

    def validate_meta_data(
            self,
            meta_str: str | None,
            idx: int,
            type: str,
            ) -> dict[str, str]:
        if meta_str is None:
            return {}

        meta_str = meta_str.strip()
        if not meta_str:
            return {}

        if not (meta_str.startswith("[") and meta_str.endswith("]")):
            raise ValueError(
                f"line {idx}: metadata must be wrapped in [ ]"
            )

        if meta_str.count("[") != 1 or meta_str.count("]") != 1:
            raise ValueError(f"line {idx}: only one metadata block is allowed")

        inner = meta_str[1:-1].strip()
        if not inner:
            return {}

        meta: dict[str, str] = {}
        for part in inner.split():
            if part.count("=") != 1:
                raise ValueError(
                    f"line {idx}: invalid metadata attribute '{part}'"
                )

            key, value = part.split("=")
            key, value = key.strip(), value.strip()

            if not key or not value:
                raise ValueError(
                    f"line {idx}: invalid metadata attribute '{part}'"
                )
            if type == "zone" and key not in self.ZONE_META_KEYS:
                raise ValueError(
                    f"line {idx}: unknown zone metadata attribute '{key}'"
                )
            if type == "connection" and key not in self.CONNECTION_META_KEYS:
                raise ValueError(
                    f"line {idx}: unknown connection metadata "
                    f"attribute '{key}'"
                )

            if key in meta:
                raise ValueError(
                    f"line {idx}: duplicate metadata attribute '{key}'"
                )

            meta[key] = value
        return meta

    def validate_zone(self, line: str, idx: int) -> dict[str, Any]:
        prefix, _, rest = line.partition(":")
        prefix = prefix.strip()
        existing_names = [el["name"] for el in self.data["zones"]]
        if prefix not in ("start_hub", "end_hub", "hub"):
            raise ValueError(
                f"line {idx}: invalid zone prefix '{prefix}'"
            )

        rest = rest.strip()

        meta_str = None
        if "[" in rest:
            body, bracket_pos = rest[: rest.index("[")], rest.index("[")
            meta_str = rest[bracket_pos:]
            rest = body.strip()
        else:
            body = rest

        tokens = body.split()
        if len(tokens) != 3:
            raise ValueError(f"line {idx}: invalid zone line format")

        name, x_raw, y_raw = tokens

        if "-" in name or " " in name:
            raise ValueError(
                f"line {idx}: zone name cannot contain dashes or spaces"
            )

        if name in existing_names:
            raise ValueError(f"line {idx}: duplicate zone name '{name}'")

        if not x_raw.lstrip("-").isdigit():
            raise ValueError(f"line {idx}: invalid x coordinate '{x_raw}'")
        if not y_raw.lstrip("-").isdigit():
            raise ValueError(f"line {idx}: invalid y coordinate '{y_raw}'")

        meta = self.validate_meta_data(meta_str, idx, "zone")

        zone_type = meta.get("zone", "normal")
        if zone_type not in self.VALID_ZONE_TYPES:
            raise ValueError(f"line {idx}: invalid zone type '{zone_type}'")

        max_drones_raw = meta.get("max_drones")
        if max_drones_raw is not None and (
            not max_drones_raw.isdigit() or int(max_drones_raw) <= 0
        ):
            raise ValueError(
                f"line {idx}: max_drones must be a positive integer"
            )

        return {
            "prefix": prefix,
            "name": name,
            "x": int(x_raw),
            "y": int(y_raw),
            "zone_type": zone_type,
            "color": meta.get("color"),
            "max_drones": int(max_drones_raw) if max_drones_raw else 1,
        }

    def validate_connection(
            self,
            line: str,
            idx: int,
            ) -> dict[str, Any]:
        prefix, _, rest = line.partition(":")
        prefix = prefix.strip()
        if prefix != "connection":
            raise ValueError(
                f"line {idx}: invalid connection prefix '{prefix}'"
            )

        rest = rest.strip()
        existing_names = [el["name"] for el in self.data["zones"]]
        meta_str = None
        if "[" in rest:
            bracket_pos = rest.index("[")
            meta_str = rest[bracket_pos:]
            rest = rest[:bracket_pos].strip()

        if "-" not in rest:
            raise ValueError(
                f"line {idx}: invalid connection format, expected 'a-b'"
            )

        a, _, b = rest.partition("-")
        a, b = a.strip(), b.strip()

        if not a or not b:
            raise ValueError(
                f"line {idx}: invalid connection format, expected 'a-b'"
            )
        if a == b:
            raise ValueError(f"line {idx}: a zone cannot connect to itself")
        if a not in existing_names:
            raise ValueError(
                f"line {idx}: connection references undefined zone '{a}'"
            )
        if b not in existing_names:
            raise ValueError(
                f"line {idx}: connection references undefined zone '{b}'"
            )

        meta = self.validate_meta_data(meta_str, idx, "connection")

        capacity_raw = meta.get("max_link_capacity")
        if capacity_raw is not None and (
            not capacity_raw.isdigit() or int(capacity_raw) <= 0
        ):
            raise ValueError(
                f"line {idx}: max_link_capacity must be a positive integer"
            )

        return {
            "zone_a": a,
            "zone_b": b,
            "max_link_capacity": int(capacity_raw) if capacity_raw else 1,
        }

    def read_line(
            self,
            line: str,
            valid_line_count: int,
            idx: int,
            ) -> None:
        splited: list[str] = line.split(":", 1)
        self.prefixe = splited[0].strip().lower()
        if valid_line_count == 1:
            self.data[splited[0].strip()] = int(splited[1].strip())
            return
        else:
            if splited[0].strip().lower() in ["hub", "start_hub", "end_hub"]:
                self.data["zones"].append(
                    self.validate_zone(line.strip().lower(), idx)
                )
            elif splited[0].strip().lower() == "connection":
                self.data["connections"].append(
                    self.validate_connection(line.strip().lower(), idx)
                )

    def get_data(self) -> dict[str, Any]:
        return self.data
