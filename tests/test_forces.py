"""
Debug forces acting on chaff particle at terminal velocity.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
from chaff_model import Particle, Atmosphere

# Test with 0.06 micrograms
mass = 6e-8  # kg
particle = Particle(
    position=np.array([0.0, 0.0, 1000.0]),
    velocity=np.array([0.0, 0.0, -1.0]),  # Start with 1 m/s downward
    mass=mass,
)

atmosphere = Atmosphere(
    wind_function=lambda pos, t: np.array([0.0, 0.0, 0.0]),
    turbulence_intensity=0.0,
)

print("Force Analysis on Chaff Particle")
print("=" * 70)
print(f"\nParticle mass: {mass*1e6:.3f} micrograms")
print(f"Weight: {mass * 9.81:.3e} N")
print(f"Length: {particle.length*1000} mm")
print(f"Diameter: {particle.diameter*1e6} micrometers")

# Get atmospheric properties
atm_props = atmosphere.get_properties(particle.position, 0.0)
rho = atm_props["density"]
nu = atm_props["kinematic_viscosity"]

print(f"\nAtmospheric conditions at 1000m:")
print(f"  Density: {rho:.3f} kg/m^3")
print(f"  Kinematic viscosity: {nu:.3e} m^2/s")

# Test at different velocities
print(f"\n{'V (m/s)':<10}{'Re':<10}{'Cd':<10}{'Area (m^2)':<15}{'F_drag (N)':<15}{'F_weight (N)':<15}")
print("-" * 70)

for v in [0.1, 0.5, 1.0, 2.0, 5.0, 10.0]:
    # Set velocity
    particle.velocity = np.array([0.0, 0.0, -v])

    v_rel = particle.velocity - atm_props["wind_velocity"]
    v_rel_mag = np.linalg.norm(v_rel)
    v_rel_dir = v_rel / v_rel_mag

    # Orientation calculation
    cos_angle = np.abs(np.dot(particle.orientation, v_rel_dir))
    sin_angle = np.sqrt(1 - cos_angle**2)
    orientation_factor = sin_angle

    # Reynolds number
    Re = v_rel_mag * particle.diameter / nu

    # Drag coefficient
    Cd = particle.drag_coefficient(Re, orientation_factor)

    # Area
    area_perpendicular = particle.length * particle.diameter
    area_parallel = np.pi * particle.diameter**2 / 4
    area = area_perpendicular * sin_angle + area_parallel * cos_angle

    # Drag force magnitude
    F_drag_mag = 0.5 * rho * v_rel_mag**2 * Cd * area
    F_weight = mass * 9.81

    print(f"{v:<10.2f}{Re:<10.3f}{Cd:<10.3f}{area:<15.3e}{F_drag_mag:<15.3e}{F_weight:<15.3e}")

print("\n" + "=" * 70)
print("Terminal velocity is when F_drag = F_weight")
