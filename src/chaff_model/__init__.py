"""
Chaff Dispersion Model

A comprehensive simulation package for modeling chaff particle dispersion
including atmospheric effects, particle dynamics, and radar cross-section calculations.
"""

__version__ = "0.1.0"

from .particle import Particle, ChaffCloud
from .atmosphere import Atmosphere
from .rcs import RCSCalculator
from .simulation import Simulation

__all__ = [
    "Particle",
    "ChaffCloud",
    "Atmosphere",
    "RCSCalculator",
    "Simulation",
]
