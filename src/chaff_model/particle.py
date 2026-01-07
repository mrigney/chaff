"""
Particle dynamics module for chaff dispersion modeling.

Handles individual chaff particle physics including drag, gravity,
and aerodynamic properties.
"""

import numpy as np
from typing import Optional, Tuple


class Particle:
    """
    Represents a single chaff particle with physical properties and state.

    Attributes:
        position: 3D position vector [x, y, z] in meters
        velocity: 3D velocity vector [vx, vy, vz] in m/s
        mass: Particle mass in kg
        length: Particle length in meters
        diameter: Particle diameter in meters
        orientation: Unit vector representing particle orientation
    """

    def __init__(
        self,
        position: np.ndarray,
        velocity: np.ndarray,
        mass: float = 3e-7,  # 0.3 micrograms default (glass fiber with aluminum coating)
        length: float = 0.025,  # 25mm default
        diameter: float = 25e-6,  # 25 micrometers default
    ):
        self.position = np.array(position, dtype=float)
        self.velocity = np.array(velocity, dtype=float)
        self.mass = mass
        self.length = length
        self.diameter = diameter
        self.orientation = self._random_orientation()

    def _random_orientation(self) -> np.ndarray:
        """Generate a random unit vector for initial orientation."""
        vec = np.random.randn(3)
        return vec / np.linalg.norm(vec)

    def drag_coefficient(self, reynolds_number: float, orientation_factor: float = 1.0) -> float:
        """
        Calculate drag coefficient based on Reynolds number for thin wire.

        Args:
            reynolds_number: Reynolds number based on characteristic length
            orientation_factor: Factor for orientation (1.0 = perpendicular, 0.0 = parallel)

        Returns:
            Drag coefficient
        """
        # For very thin wires (aspect ratio >> 1), use different correlations
        if reynolds_number < 1:
            # Stokes flow regime for thin cylinder
            # Cd is much higher for thin wires perpendicular to flow
            return 8.0 * np.pi / (reynolds_number + 1e-10) * orientation_factor
        elif reynolds_number < 100:
            # Transitional regime for thin cylinders
            base_cd = 10.0 / (reynolds_number**0.5)
            return base_cd * orientation_factor + 0.1 * (1 - orientation_factor)
        else:
            # Turbulent regime - thin cylinder perpendicular to flow
            # Cd ≈ 1.2 for thin wires, much higher than bluff bodies
            perpendicular_cd = 1.2
            parallel_cd = 0.1  # Much lower when parallel to flow
            return perpendicular_cd * orientation_factor + parallel_cd * (1 - orientation_factor)

    def update(self, dt: float, air_density: float, air_velocity: np.ndarray,
               kinematic_viscosity: float, gravity: float = 9.81,
               turbulent_diffusion_coeff: float = 0.1):
        """
        Update particle state using semi-implicit Euler integration.

        Args:
            dt: Time step in seconds
            air_density: Air density in kg/m³
            air_velocity: Wind velocity vector in m/s
            kinematic_viscosity: Kinematic viscosity in m²/s
            gravity: Gravitational acceleration in m/s²
            turbulent_diffusion_coeff: Turbulent diffusion coefficient in m²/s
        """
        # Calculate added mass effect
        # For a thin cylinder, the added mass coefficient C_a ≈ 1.0
        # when accelerating perpendicular to the cylinder axis
        particle_volume = np.pi * (self.diameter / 2)**2 * self.length
        added_mass = 1.0 * air_density * particle_volume
        effective_mass = self.mass + added_mass

        # Relative velocity
        v_rel = self.velocity - air_velocity
        v_rel_mag = np.linalg.norm(v_rel)

        if v_rel_mag < 1e-10:
            # Avoid division by zero
            drag_force = np.zeros(3)
        else:
            # Calculate orientation factor (angle between wire and flow direction)
            v_rel_dir = v_rel / v_rel_mag
            cos_angle = np.abs(np.dot(self.orientation, v_rel_dir))
            sin_angle = np.sqrt(1 - cos_angle**2)  # Angle from parallel
            orientation_factor = sin_angle  # 1.0 when perpendicular, 0.0 when parallel

            # Reynolds number based on diameter (characteristic length for thin wire)
            Re = v_rel_mag * self.diameter / kinematic_viscosity

            # Drag coefficient accounting for orientation
            Cd = self.drag_coefficient(Re, orientation_factor)

            # Projected area depends on orientation
            # Perpendicular: A = length * diameter
            # Parallel: A ≈ π * diameter²/4
            area_perpendicular = self.length * self.diameter
            area_parallel = np.pi * self.diameter**2 / 4
            area = area_perpendicular * sin_angle + area_parallel * cos_angle

            # Correct drag force formula: F = 0.5 * ρ * v² * Cd * A
            drag_force = -0.5 * air_density * v_rel_mag**2 * Cd * area * v_rel_dir

        # Gravitational force
        gravity_force = np.array([0, 0, -self.mass * gravity])

        # Turbulent diffusion force (stochastic)
        # Based on turbulent kinetic energy dissipation
        # Using Langevin equation: F_turb = sqrt(2 * D * m / dt) * N(0,1)
        if turbulent_diffusion_coeff > 0:
            diffusion_magnitude = np.sqrt(2 * turbulent_diffusion_coeff * self.mass / dt)
            turbulent_force = diffusion_magnitude * np.random.randn(3)
        else:
            turbulent_force = np.zeros(3)

        # Total acceleration using effective mass (includes added mass effect)
        acceleration = (drag_force + gravity_force + turbulent_force) / effective_mass

        # Clamp acceleration to prevent numerical instability
        acc_mag = np.linalg.norm(acceleration)
        max_acceleration = 1000.0  # m/s² (about 100g)
        if acc_mag > max_acceleration:
            acceleration = acceleration / acc_mag * max_acceleration

        # Update velocity and position
        self.velocity += acceleration * dt
        self.position += self.velocity * dt

        # Clamp velocity to prevent extreme speeds
        vel_mag = np.linalg.norm(self.velocity)
        max_velocity = 100.0  # m/s
        if vel_mag > max_velocity:
            self.velocity = self.velocity / vel_mag * max_velocity

        # Prevent particles from going underground or to extreme altitudes
        if self.position[2] < 0:
            self.position[2] = 0
            self.velocity[2] = max(0, self.velocity[2])  # Stop downward motion at ground
        elif self.position[2] > 50000:  # 50km altitude limit
            self.position[2] = 50000
            self.velocity[2] = min(0, self.velocity[2])

        # Update orientation (simplified tumbling model)
        if v_rel_mag > 0.1:
            tumble_rate = v_rel_mag * 0.5  # Tumbling rate proportional to velocity
            rotation_axis = np.cross(self.orientation, v_rel_dir)
            if np.linalg.norm(rotation_axis) > 1e-10:
                rotation_axis /= np.linalg.norm(rotation_axis)
                angle = tumble_rate * dt
                # Simple rotation update
                self.orientation += np.cross(rotation_axis, self.orientation) * angle
                self.orientation /= np.linalg.norm(self.orientation)


class ChaffCloud:
    """
    Manages a collection of chaff particles.
    """

    def __init__(self, num_particles: int, initial_position: np.ndarray,
                 initial_velocity: np.ndarray, dispersion_velocity: float = 10.0):
        """
        Initialize a chaff cloud.

        Args:
            num_particles: Number of particles in the cloud
            initial_position: Center position of initial deployment [x, y, z]
            initial_velocity: Initial velocity of deployment [vx, vy, vz]
            dispersion_velocity: Initial radial dispersion speed in m/s
        """
        self.particles = []

        for _ in range(num_particles):
            # Add random dispersion to initial velocity
            dispersion = np.random.randn(3)
            dispersion = dispersion / np.linalg.norm(dispersion) * dispersion_velocity

            # Small random offset in position
            pos_offset = np.random.randn(3) * 0.1

            particle = Particle(
                position=initial_position + pos_offset,
                velocity=initial_velocity + dispersion,
            )
            self.particles.append(particle)

    def update(self, dt: float, air_density: float, air_velocity: np.ndarray,
               kinematic_viscosity: float, turbulent_diffusion_coeff: float = 0.1):
        """Update all particles in the cloud."""
        for particle in self.particles:
            particle.update(dt, air_density, air_velocity, kinematic_viscosity,
                          turbulent_diffusion_coeff=turbulent_diffusion_coeff)

    def get_positions(self) -> np.ndarray:
        """Get positions of all particles as Nx3 array."""
        return np.array([p.position for p in self.particles])

    def get_velocities(self) -> np.ndarray:
        """Get velocities of all particles as Nx3 array."""
        return np.array([p.velocity for p in self.particles])

    def get_center_of_mass(self) -> np.ndarray:
        """Calculate center of mass of the cloud."""
        positions = self.get_positions()
        return np.mean(positions, axis=0)

    def get_spread(self) -> float:
        """Calculate RMS spread of cloud from center of mass."""
        positions = self.get_positions()
        com = self.get_center_of_mass()
        distances = np.linalg.norm(positions - com, axis=1)
        return np.sqrt(np.mean(distances**2))
