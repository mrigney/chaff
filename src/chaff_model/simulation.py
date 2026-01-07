"""
Simulation orchestration module.

Manages the time-stepping and coordination of all simulation components.
"""

import numpy as np
from typing import Optional, List, Dict
from .particle import ChaffCloud
from .atmosphere import Atmosphere
from .rcs import RCSCalculator


class Simulation:
    """
    Main simulation class that orchestrates chaff dispersion modeling.
    """

    def __init__(
        self,
        chaff_cloud: ChaffCloud,
        atmosphere: Atmosphere,
        rcs_calculator: Optional[RCSCalculator] = None,
        dt: float = 0.1,
        turbulent_diffusion_coeff: float = 0.1,
    ):
        """
        Initialize simulation.

        Args:
            chaff_cloud: ChaffCloud to simulate
            atmosphere: Atmosphere model
            rcs_calculator: Optional RCS calculator for radar signature
            dt: Time step in seconds
            turbulent_diffusion_coeff: Turbulent diffusion coefficient in m²/s
        """
        self.chaff_cloud = chaff_cloud
        self.atmosphere = atmosphere
        self.rcs_calculator = rcs_calculator
        self.dt = dt
        self.turbulent_diffusion_coeff = turbulent_diffusion_coeff

        # Simulation state
        self.time = 0.0
        self.history: List[Dict] = []

    def step(self):
        """
        Advance simulation by one time step.
        """
        # Get atmospheric properties for each particle
        # For efficiency, we'll use average altitude for now
        positions = self.chaff_cloud.get_positions()
        avg_altitude = np.mean(positions[:, 2])

        # Get atmospheric properties at average position
        avg_position = self.chaff_cloud.get_center_of_mass()
        atm_props = self.atmosphere.get_properties(avg_position, self.time)

        # Update all particles
        self.chaff_cloud.update(
            self.dt,
            atm_props["density"],
            atm_props["wind_velocity"],
            atm_props["kinematic_viscosity"],
            self.turbulent_diffusion_coeff,
        )

        # Advance time
        self.time += self.dt

    def run(self, duration: float, save_interval: float = 1.0,
            radar_position: Optional[np.ndarray] = None) -> List[Dict]:
        """
        Run simulation for specified duration.

        Args:
            duration: Simulation duration in seconds
            save_interval: How often to save state (seconds)
            radar_position: Optional radar position for RCS calculations

        Returns:
            List of dictionaries containing simulation history
        """
        num_steps = int(duration / self.dt)
        save_every = int(save_interval / self.dt)

        self.history = []

        for step in range(num_steps):
            # Save state at intervals
            if step % save_every == 0:
                state = self._capture_state(radar_position)
                self.history.append(state)

            # Advance simulation
            self.step()

        # Save final state
        state = self._capture_state(radar_position)
        self.history.append(state)

        return self.history

    def _capture_state(self, radar_position: Optional[np.ndarray] = None) -> Dict:
        """
        Capture current simulation state.

        Args:
            radar_position: Optional radar position for RCS calculation

        Returns:
            Dictionary with current state information
        """
        positions = self.chaff_cloud.get_positions()
        velocities = self.chaff_cloud.get_velocities()
        com = self.chaff_cloud.get_center_of_mass()
        spread = self.chaff_cloud.get_spread()

        state = {
            "time": self.time,
            "positions": positions.copy(),
            "velocities": velocities.copy(),
            "center_of_mass": com,
            "spread": spread,
            "num_particles": len(self.chaff_cloud.particles),
        }

        # Add RCS data if calculator provided
        if self.rcs_calculator is not None and radar_position is not None:
            rcs_linear = self.rcs_calculator.cloud_rcs(
                self.chaff_cloud, radar_position
            )
            rcs_db = self.rcs_calculator.rcs_dbsm(rcs_linear)

            state["rcs_linear"] = rcs_linear
            state["rcs_dbsm"] = rcs_db

        return state

    def get_summary(self) -> Dict:
        """
        Get summary statistics of the simulation.

        Returns:
            Dictionary with summary statistics
        """
        if not self.history:
            return {"error": "No simulation data available"}

        times = [state["time"] for state in self.history]
        spreads = [state["spread"] for state in self.history]
        coms = np.array([state["center_of_mass"] for state in self.history])

        # Calculate drift distance
        initial_com = coms[0]
        final_com = coms[-1]
        drift_distance = np.linalg.norm(final_com - initial_com)

        # Calculate drift direction
        drift_vector = final_com - initial_com
        drift_direction = drift_vector / np.linalg.norm(drift_vector) if drift_distance > 0 else np.zeros(3)

        summary = {
            "total_time": times[-1] if times else 0,
            "initial_spread": spreads[0] if spreads else 0,
            "final_spread": spreads[-1] if spreads else 0,
            "max_spread": max(spreads) if spreads else 0,
            "drift_distance": drift_distance,
            "drift_direction": drift_direction,
            "num_particles": self.chaff_cloud.particles.__len__(),
        }

        # Add RCS statistics if available
        if self.rcs_calculator is not None and "rcs_dbsm" in self.history[0]:
            rcs_values = [state["rcs_dbsm"] for state in self.history]
            summary["initial_rcs_dbsm"] = rcs_values[0]
            summary["final_rcs_dbsm"] = rcs_values[-1]
            summary["max_rcs_dbsm"] = max(rcs_values)
            summary["min_rcs_dbsm"] = min(rcs_values)

        return summary

    def reset(self):
        """Reset simulation to initial state."""
        self.time = 0.0
        self.history = []
