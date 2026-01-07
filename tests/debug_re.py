"""Debug Reynolds number and drag coefficient."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
from chaff_model import Particle

# Parameters
v = 1.0  # m/s (test velocity)
diameter = 25e-6  # m
nu = 1.5e-5  # m^2/s (kinematic viscosity at sea level)

Re = v * diameter / nu

print(f"Reynolds Number Calculation:")
print(f"  Velocity: {v} m/s")
print(f"  Diameter: {diameter*1e6} micrometers")
print(f"  Kinematic viscosity: {nu} m^2/s")
print(f"  Reynolds number: {Re:.3f}")
print()

# Create particle to test drag coefficient
particle = Particle(
    position=np.array([0, 0, 1000]),
    velocity=np.array([0, 0, 0]),
)

# Test different orientation factors
for orientation_factor in [0.0, 0.5, 0.7, 1.0]:
    Cd = particle.drag_coefficient(Re, orientation_factor)
    print(f"Orientation factor {orientation_factor:.1f}: Cd = {Cd:.3f}")
