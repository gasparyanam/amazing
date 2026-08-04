"""
Module for parsing maze configuration files.

This module provides data models and functions to read, validate,
and parse the configuration settings required for maze generation.
"""

from enum import Enum
from typing import Any, IO, Optional, Tuple

from pydantic import (BaseModel, Field, ValidationError,
                      field_validator, model_validator)

from errors import ConfigFormatError, LineFormatError


class ConfigFields(Enum):
    width = "WIDTH"
    height = "HEIGHT"
    entry = "ENTRY"
    exit = "EXIT"
    output_file = "OUTPUT_FILE"
    perfect = "PERFECT"
    seed = "SEED"
    algorithm = "ALGORITHM"


class Line(BaseModel):
    field: ConfigFields
    value: Any


class Algorithm(str, Enum):
    dfs = "DFS"
    prim = "PRIM"


class DisplayMode(str, Enum):
    terminal = "TERMINAL"
    mlx = "MLX"


class Config(BaseModel):
    """Pydantic model representing the maze configuration."""
    width: int = Field(..., ge=1)
    height: int = Field(..., ge=1)
    entry: tuple[int, int] = Field(...)
    exit: tuple[int, int] = Field(...)
    output_file: str = Field(min_length=1)
    perfect: bool
    seed: Optional[str] = Field(default=None)
    algorithm: str = Field(default="dfs")
    dmode: Optional[DisplayMode] = Field(default=DisplayMode.terminal)
    is_ft: bool = True
    model_config = {"validate_assignment": True}

    @field_validator("algorithm", mode="before")
    @classmethod
    def parse_algorithm(cls, value: Any) -> str:
        if value is None:
            return "dfs"
        if isinstance(value, Algorithm):
            return value.value.lower()
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in Algorithm.__members__:
                return normalized
            if normalized in {member.value.lower() for member in Algorithm}:
                return normalized
        raise ConfigFormatError("The name of the algorithm must "
                                "be either 'dfs' or 'prim'")

    @field_validator("perfect", mode="before")
    @classmethod
    def parse_perfect(cls, value: Any) -> bool:
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"true", "1", "yes", "y"}:
                return True
            if normalized in {"false", "0", "no", "n", "none", "null"}:
                return False
        raise ConfigFormatError("PERFECT must be a boolean value!")

    @field_validator("seed", mode="before")
    @classmethod
    def parse_seed(cls, value: Any) -> Optional[str]:
        if value is None:
            return None
        if isinstance(value, str):
            normalized = value.strip()
            if normalized.lower() in {"none", "null", "nil", ""}:
                return None
            return normalized
        return str(value)

    @field_validator("entry", "exit", mode="before")
    @classmethod
    def parse_entry(cls, value: Any) -> tuple[int, int]:
        if isinstance(value, tuple) and len(value) == 2:
            return (int(value[0]), int(value[1]))
        if value is None or str(value).strip() == "":
            raise ConfigFormatError("No ENTRY or EXIT!")
        if isinstance(value, str):
            parts = [part.strip() for part in value.split(",")]
        else:
            parts = [str(value)]
        if len(parts) != 2:
            raise LineFormatError("Wrong ENTRY or EXIT value format!")
        try:
            return (int(parts[0]), int(parts[1]))
        except ValueError as exc:
            raise LineFormatError("ENTRY and EXIT coordinates "
                                  "must be integers!") from exc

    @model_validator(mode="after")
    def val_cont_rules(self) -> "Config":
        if self.entry[0] < 0 or self.entry[1] < 0:
            raise LineFormatError("some ENTRY coordinate is negative!")
        if self.exit[0] < 0 or self.exit[1] < 0:
            raise LineFormatError("some EXIT coordinate is negative!")
        if self.entry[0] >= self.width or self.entry[1] >= self.height:
            raise LineFormatError("some ENTRY coordinate is "
                                  "too big and out of border!")
        if self.exit[0] >= self.width or self.exit[1] >= self.height:
            raise LineFormatError("some EXIT coordinate is "
                                  "too big and out of border!")
        if self.exit[0] == self.entry[0] and self.exit[1] == self.entry[1]:
            raise ConfigFormatError("ENTRY and EXIT overlap!")
        if not self.output_file.endswith(".txt"):
            raise ConfigFormatError("Wrong format for output file")
        return self


def parce_lines(filename: IO[str]) -> list["Line"]:
    """Parse configuration lines from a file object.

    Args:
        filename (IO[str]): A file object open for reading.

    Returns:
        list[Line]: A list of valid configuration lines.

    Raises:
        LineFormatError: If a line is improperly formatted.
        ConfigFormatError: If an unknown key is provided.
    """
    raw_lines = [
        line.strip()
        for line in filename.readlines()
        if not line.lstrip().startswith("#") and line.strip()
    ]
    form_lines: list[Line] = []
    for line in raw_lines:
        key, separator, value = line.partition("=")
        if separator != "=" or not key.strip():
            raise LineFormatError(f"Invalid config line '{line}' format")
        key = key.strip()
        value = value.strip()
        if key != key.upper():
            raise LineFormatError(f"Key '{key}' is not uppercase!")
        try:
            form_lines.append(Line(field=ConfigFields[key.lower()],
                                   value=value))
        except KeyError as exc:
            raise ConfigFormatError(f"Key {key} is not accepted!") from exc
    return form_lines


def get_init(lines: list[Any]) -> dict[Any, Any]:
    """Convert parsed lines into an initialization dictionary.

    Args:
        lines (list[Any]): List of parsed Line objects.

    Returns:
        dict[Any, Any]: Dictionary mapping config fields to values.

    Raises:
        ConfigFormatError: If a configuration key is repeated.
    """
    res: dict[Any, Any] = {field.name: None for field in ConfigFields}
    for line in lines:
        if res[line.field.name] is not None:
            raise ConfigFormatError("Repeated config key "
                                    f"'{line.field.name}'!")
        res[line.field.name] = line.value
    if res["algorithm"] is None:
        res["algorithm"] = "dfs"
    return res


def parse(config_file: str) -> Config | None:
    """Parse a configuration file and return a Config object.

    Args:
        config_file (str): Path to the configuration file.

    Returns:
        Config | None: Parsed Config object, or None if errors occur.
    """
    try:
        with open(config_file, "r", encoding="utf-8") as handle:
            lines = parce_lines(handle)
            if len(lines) < 6:
                raise ConfigFormatError("Too few lines!")
            init_dict = get_init(lines)
            config = Config(**init_dict)
            if config.width < 9 or config.height < 7:
                config.is_ft = False
            return config
    except FileNotFoundError:
        print(f"Config file {config_file} not found!")
    except PermissionError:
        print(f"No read permission to config file {config_file}!")
    except ConfigFormatError as exc:
        print(exc)
    except ValidationError as exc:
        print("Validation error:", exc)
    return None


if __name__ == "__main__":
    parse("config.txt")
