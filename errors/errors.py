"""Module containing custom exceptions for the A-Maze-ing project."""

class ConfigFormatError(Exception):
    """Exception raised for general configuration format errors."""
    def __init__(self, msg: str = "Invalid config format!"):
        super().__init__("ConfigFormatError:" + msg)


class LineFormatError(ConfigFormatError):
    """Exception raised for specific configuration line format errors."""
    def __init__(self, msg: str = "Invalid config line format!"):
        super().__init__("LineFormatError:" + msg)
