"""
Debug drag forces to understand terminal velocity calculation.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np

# Test parameters
mass = 1e-6  # kg (1 microgram)
length = 0.025  # m (25mm)
diameter = 25e-6  # m (25 micrometers)
rho = 1.225  # kg/m^3 at sea level
g = 9.81  # m/s^2

# Terminal velocity: drag force = weight
# F_drag = 0.5 * rho * v^2 * Cd * A
# F_weight = m * g

weight = mass * g

print("Chaff Particle Terminal Velocity Analysis")
print("=" * 60)
print(f"\nParticle Properties:")
print(f"  Mass: {mass*1e6:.2f} micrograms = {mass:.2e} kg")
print(f"  Length: {length*1000:.1f} mm")
print(f"  Diameter: {diameter*1e6:.1f} micrometers")
print(f"  Weight: {weight:.2e} N")

# Calculate for different orientations
print(f"\nTerminal Velocity Calculations:")
print("-" * 60)

# Perpendicular orientation (worst case - most drag)
area_perp = length * diameter
print(f"\nPerpendicular Orientation (maximum drag):")
print(f"  Projected area: {area_perp:.2e} m^2")

# Try different Cd values
for Cd in [0.5, 1.0, 1.2, 2.0]:
    # v_terminal = sqrt(2 * weight / (rho * Cd * A))
    v_term_perp = np.sqrt(2 * weight / (rho * Cd * area_perp))
    print(f"  Cd={Cd:.1f}: v_terminal = {v_term_perp:.3f} m/s")

# Calculate aspect ratio
aspect_ratio = length / diameter
print(f"\nAspect Ratio: {aspect_ratio:.0f} (very thin wire)")

# Volume and theoretical calculations
volume = np.pi * (diameter/2)**2 * length
print(f"\nVolume: {volume:.2e} m^3")

# If aluminum (common chaff material): density ~2700 kg/m^3
rho_aluminum = 2700  # kg/m^3
mass_aluminum = volume * rho_aluminum
print(f"If solid aluminum: mass = {mass_aluminum*1e6:.2f} micrograms")

# Actual mass is 1 microgram, so it's VERY light (might be coated/hollow)
print(f"Actual mass: {mass*1e6:.2f} micrograms")
print(f"  This suggests the fiber is very thin-walled or coated")

# More realistic calculation with average orientation
# For tumbling wire, average sin^2(theta) = 0.5
avg_orientation = 0.7  # sqrt(0.5)
area_avg = area_perp * avg_orientation
Cd_avg = 1.2

print(f"\nTumbling Average Orientation:")
print(f"  Effective area: {area_avg:.2e} m^2")
print(f"  Cd (average): {Cd_avg:.1f}")
v_term_avg = np.sqrt(2 * weight / (rho * Cd_avg * area_avg))
print(f"  v_terminal = {v_term_avg:.3f} m/s")

print("\n" + "=" * 60)
print("Expected terminal velocity: 0.5 - 2.0 m/s for real chaff")
print("=" * 60)
