"""
Atmospheric modeling module for chaff dispersion.

Provides atmospheric property calculations and wind field models.
"""

import numpy as np
from typing import Callable, Optional


class Atmosphere:
    """
    Models atmospheric conditions affecting chaff dispersion.

    Handles air density, temperature, pressure, wind, and turbulence.
    """

    def __init__(
        self,
        ground_level_temp: float = 288.15,  # 15°C in Kelvin
        ground_level_pressure: float = 101325,  # Pa (sea level)
        wind_function: Optional[Callable] = None,
        turbulence_intensity: float = 0.1,
    ):
        """
        Initialize atmospheric model.

        Args:
            ground_level_temp: Ground temperature in Kelvin
            ground_level_pressure: Ground pressure in Pascals
            wind_function: Function(position, time) -> wind_velocity vector
            turbulence_intensity: Turbulence intensity (0-1 scale)
        """
        self.ground_temp = ground_level_temp
        self.ground_pressure = ground_level_pressure
        self.turbulence_intensity = turbulence_intensity

        # Use constant wind if no function provided
        if wind_function is None:
            self.wind_function = lambda pos, t: np.array([5.0, 0.0, 0.0])  # 5 m/s eastward
        else:
            self.wind_function = wind_function

        # Physical constants
        self.R = 287.05  # Specific gas constant for dry air (J/kg·K)
        self.g = 9.81  # Gravitational acceleration (m/s²)
        self.gamma = 1.4  # Heat capacity ratio for air

    def temperature(self, altitude: float) -> float:
        """
        Calculate temperature at given altitude using ISA model.

        Args:
            altitude: Altitude in meters

        Returns:
            Temperature in Kelvin
        """
        # Troposphere temperature lapse rate: -6.5 K/km
        if altitude < 11000:
            return self.ground_temp - 0.0065 * altitude
        # Stratosphere (isothermal layer)
        else:
            return 216.65  # Standard temperature at tropopause

    def pressure(self, altitude: float) -> float:
        """
        Calculate pressure at given altitude using barometric formula.

        Args:
            altitude: Altitude in meters

        Returns:
            Pressure in Pascals
        """
        T0 = self.ground_temp
        if altitude < 11000:
            # Troposphere
            temp = self.temperature(altitude)
            return self.ground_pressure * (temp / T0) ** (self.g / (0.0065 * self.R))
        else:
            # Stratosphere
            # Calculate pressure at 11km boundary
            temp_11km = self.temperature(11000)
            p_11km = self.ground_pressure * (temp_11km / T0) ** (self.g / (0.0065 * self.R))
            return p_11km * np.exp(-self.g * (altitude - 11000) / (self.R * 216.65))

    def density(self, altitude: float) -> float:
        """
        Calculate air density at given altitude.

        Args:
            altitude: Altitude in meters

        Returns:
            Density in kg/m³
        """
        p = self.pressure(altitude)
        T = self.temperature(altitude)
        return p / (self.R * T)

    def kinematic_viscosity(self, altitude: float) -> float:
        """
        Calculate kinematic viscosity at given altitude.

        Args:
            altitude: Altitude in meters

        Returns:
            Kinematic viscosity in m²/s
        """
        T = self.temperature(altitude)

        # Sutherland's formula for dynamic viscosity
        T0 = 273.15
        mu0 = 1.716e-5  # Reference viscosity at T0 (Pa·s)
        S = 110.4  # Sutherland's constant for air (K)

        mu = mu0 * (T / T0) ** 1.5 * (T0 + S) / (T + S)

        # Kinematic viscosity
        rho = self.density(altitude)
        if rho < 1e-10:  # Prevent division by near-zero density at extreme altitudes
            return mu / 1e-10
        return mu / rho

    def wind_velocity(self, position: np.ndarray, time: float) -> np.ndarray:
        """
        Get wind velocity at given position and time.

        Args:
            position: 3D position vector [x, y, z]
            time: Current simulation time

        Returns:
            Wind velocity vector [vx, vy, vz]
        """
        # Base wind from provided function
        base_wind = self.wind_function(position, time)

        # Add turbulence
        if self.turbulence_intensity > 0:
            turbulence = np.random.randn(3) * self.turbulence_intensity * np.linalg.norm(base_wind)
            return base_wind + turbulence
        else:
            return base_wind

    def get_properties(self, position: np.ndarray, time: float) -> dict:
        """
        Get all atmospheric properties at a given position and time.

        Args:
            position: 3D position vector [x, y, z]
            time: Current simulation time

        Returns:
            Dictionary containing density, temperature, pressure, wind, viscosity
        """
        altitude = position[2]  # z-coordinate is altitude

        return {
            "density": self.density(altitude),
            "temperature": self.temperature(altitude),
            "pressure": self.pressure(altitude),
            "wind_velocity": self.wind_velocity(position, time),
            "kinematic_viscosity": self.kinematic_viscosity(altitude),
        }


def create_wind_profile(wind_speed_10m: float = 5.0, wind_direction: float = 0.0,
                       roughness_length: float = 0.1) -> Callable:
    """
    Create a logarithmic wind profile function.

    Args:
        wind_speed_10m: Wind speed at 10m height in m/s
        wind_direction: Wind direction in degrees (0=North, 90=East)
        roughness_length: Surface roughness length in meters

    Returns:
        Wind function compatible with Atmosphere class
    """
    # Convert direction to radians and create unit vector
    direction_rad = np.radians(wind_direction)
    wind_dir_vector = np.array([np.sin(direction_rad), np.cos(direction_rad), 0.0])

    # von Karman constant
    kappa = 0.4

    def wind_function(position: np.ndarray, time: float) -> np.ndarray:
        altitude = max(position[2], roughness_length)

        # Logarithmic wind profile
        u_star = wind_speed_10m * kappa / np.log(10.0 / roughness_length)
        wind_speed = (u_star / kappa) * np.log(altitude / roughness_length)

        return wind_speed * wind_dir_vector

    return wind_function
