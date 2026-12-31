"""Common starter interface for each isolated synthetic implementation task."""


def api_version():
    """Existing API; preserve compatibility."""
    return "pilot-r1"


def evaluate(data):
    """Return a bool under the assigned local policy. Do not mutate data."""
    raise NotImplementedError
