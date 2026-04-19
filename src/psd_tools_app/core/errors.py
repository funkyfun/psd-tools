"""Domain-specific exceptions with user-readable messages."""


class PsdToolsAppError(Exception):
    """Base exception for expected application failures."""


class ParseError(PsdToolsAppError):
    """Raised when a PSD file cannot be parsed."""


class ExportError(PsdToolsAppError):
    """Raised when JSON, image, or zip export fails."""


class NamingError(PsdToolsAppError):
    """Raised when a layer name cannot be normalized or resolved."""
