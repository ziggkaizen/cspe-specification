"""Public experimental CSPE syntax-only API."""
from .parser import CANDIDATE_BLOB, CANDIDATE_ID, parse_bytes, parse_file

__all__ = ["CANDIDATE_BLOB", "CANDIDATE_ID", "parse_bytes", "parse_file"]
