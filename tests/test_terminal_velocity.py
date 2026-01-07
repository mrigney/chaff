"""
Test terminal velocity of chaff particles to verify realistic physics.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
from chaff_model import Particle, Atmosphere

def test_terminal_velocity():
    """
    Test that a single chaff particle reaches realistic terminal velocity.
    Expected terminal velocity for chaff: ~0.5-2 m/s
    """
    print("Testing Terminal Velocity of Chaff Particle")
    print("=" * 60)

    # Create a particle at 1000m altitude, initially at rest
    particle = Particle(
        position=np.array([0.0, 0.0, 1000.0]),
        velocity=np.array([0.0, 0.0, 0.0]),
    )

    # Create atmosphere (no wind for this test)
    atmosphere = Atmosphere(
        wind_function=lambda pos, t: np.array([0.0, 0.0, 0.0]),
        turbulence_intensity=0.0,
    )

    print(f"\nParticle properties:")
    print(f"  Mass: {particle.mass*1e6:.2f} µg")
    print(f"  Length: {particle.length*1000:.1f} mm")
    print(f"  Diameter: {particle.diameter*1e6:.1f} µm")

    # Simulate for 30 seconds with small time step
    dt = 0.01
    time = 0.0
    duration = 30.0

    velocities = []
    times = []

    while time < duration:
        # Get atmospheric properties
        altitude = particle.position[2]
        atm_props = atmosphere.get_properties(particle.position, time)

        # Update particle
        particle.update(
            dt,
            atm_props["density"],
            atm_props["wind_velocity"],
            atm_props["kinematic_viscosity"],
        )

        # Record vertical velocity
        if int(time * 10) % 10 == 0:  # Every 1 second
            v_vertical = particle.velocity[2]
            velocities.append(abs(v_vertical))
            times.append(time)

        time += dt

    # Terminal velocity is the final velocity (should be steady)
    terminal_velocity = abs(particle.velocity[2])

    print(f"\nSimulation Results:")
    print(f"  Duration: {duration:.1f} s")
    print(f"  Final altitude: {particle.position[2]:.1f} m")
    print(f"  Altitude lost: {1000 - particle.position[2]:.1f} m")
    print(f"\nTerminal velocity: {terminal_velocity:.3f} m/s")

    # Check if in realistic range
    if 0.3 < terminal_velocity < 3.0:
        print("  ✓ PASS: Terminal velocity is realistic for chaff!")
    else:
        print(f"  ✗ FAIL: Terminal velocity should be 0.5-2 m/s, got {terminal_velocity:.3f} m/s")

    # Show velocity evolution
    print(f"\nVelocity evolution (first 10 seconds):")
    for i, (t, v) in enumerate(zip(times[:11], velocities[:11])):
        print(f"  t={t:4.1f}s: v={v:.3f} m/s")

    return terminal_velocity


if __name__ == "__main__":
    test_terminal_velocity()
