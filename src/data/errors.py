class DataUnavailableError(RuntimeError):
    """Raised when a source gives no usable data (network, unknown symbol, missing file)."""
