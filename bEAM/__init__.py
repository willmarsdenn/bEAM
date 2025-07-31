"""bEAM - A simple Python library for InforEAM equipment operations at CERN."""

from . import types
from ._version import VERSION
from .client import InforEAM

__version__ = VERSION

__all__ = ["InforEAM", "__version__", "types"]
