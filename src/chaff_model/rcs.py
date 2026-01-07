"""
Radar Cross Section (RCS) calculation module for chaff clouds.

Calculates the radar signature of individual particles and chaff clouds.
"""

import numpy as np
from typing import List
from .particle import Particle, ChaffCloud


class RCSCalculator:
    """
    Calculates radar cross-section for chaff particles and clouds.
    """

    def __init__(self, frequency: float = 10e9):
        """
        Initialize RCS calculator.

        Args:
            frequency: Radar frequency in Hz (default 10 GHz, X-band)
        """
        self.frequency = frequency
        self.wavelength = 3e8 / frequency  # c / f
        self.k = 2 * np.pi / self.wavelength  # Wave number

    def particle_rcs(self, particle: Particle, radar_direction: np.ndarray) -> float:
        """
        Calculate RCS of a single chaff particle.

        Uses thin dipole approximation for resonant length chaff.

        Args:
            particle: Chaff particle
            radar_direction: Unit vector pointing toward radar

        Returns:
            RCS in square meters
        """
        # Normalize radar direction
        radar_dir = radar_direction / np.linalg.norm(radar_direction)

        # Angle between particle orientation and radar direction
        cos_theta = np.abs(np.dot(particle.orientation, radar_dir))

        # Resonant length (half-wavelength)
        resonant_length = self.wavelength / 2

        # Length ratio factor
        length_ratio = particle.length / resonant_length

        # Thin dipole RCS formula
        # Maximum RCS when particle is perpendicular to radar beam
        sin_theta = np.sqrt(1 - cos_theta**2)

        if length_ratio > 0.4 and length_ratio < 0.6:
            # Near resonance - enhanced RCS
            rcs_max = 0.86 * self.wavelength**2
        else:
            # Off-resonance
            detuning_factor = np.sinc(self.k * particle.length / 2) ** 2
            rcs_max = 0.86 * self.wavelength**2 * detuning_factor

        # Angular dependence (dipole pattern)
        rcs = rcs_max * sin_theta**2

        return rcs

    def cloud_rcs(self, chaff_cloud: ChaffCloud, radar_position: np.ndarray) -> float:
        """
        Calculate total RCS of a chaff cloud.

        Accounts for coherent and incoherent scattering.

        Args:
            chaff_cloud: ChaffCloud object
            radar_position: Position of radar [x, y, z]

        Returns:
            Total cloud RCS in square meters
        """
        total_rcs = 0.0

        for particle in chaff_cloud.particles:
            # Direction from particle to radar
            radar_vec = radar_position - particle.position
            radar_distance = np.linalg.norm(radar_vec)

            if radar_distance > 0:
                radar_direction = radar_vec / radar_distance
                particle_rcs = self.particle_rcs(particle, radar_direction)
                total_rcs += particle_rcs

        return total_rcs

    def cloud_rcs_coherent(self, chaff_cloud: ChaffCloud,
                          radar_position: np.ndarray) -> complex:
        """
        Calculate coherent RCS (complex-valued) accounting for phase.

        Args:
            chaff_cloud: ChaffCloud object
            radar_position: Position of radar [x, y, z]

        Returns:
            Complex coherent RCS amplitude
        """
        coherent_sum = 0.0 + 0.0j

        for particle in chaff_cloud.particles:
            # Direction and distance from particle to radar
            radar_vec = radar_position - particle.position
            radar_distance = np.linalg.norm(radar_vec)

            if radar_distance > 0:
                radar_direction = radar_vec / radar_distance

                # Individual particle RCS
                particle_rcs = self.particle_rcs(particle, radar_direction)

                # Phase based on round-trip distance
                phase = 2 * self.k * radar_distance

                # Add coherently with phase
                amplitude = np.sqrt(particle_rcs)
                coherent_sum += amplitude * np.exp(1j * phase)

        # Total coherent RCS
        return np.abs(coherent_sum) ** 2

    def rcs_dbsm(self, rcs_linear: float) -> float:
        """
        Convert linear RCS to dBsm (dB relative to 1 square meter).

        Args:
            rcs_linear: RCS in square meters

        Returns:
            RCS in dBsm
        """
        return 10 * np.log10(max(rcs_linear, 1e-20))  # Avoid log(0)

    def effective_cloud_size(self, chaff_cloud: ChaffCloud,
                            radar_position: np.ndarray,
                            threshold_db: float = -10) -> float:
        """
        Estimate effective cloud size based on RCS contribution threshold.

        Args:
            chaff_cloud: ChaffCloud object
            radar_position: Position of radar
            threshold_db: RCS threshold in dB below peak

        Returns:
            Effective radius in meters
        """
        cloud_center = chaff_cloud.get_center_of_mass()
        positions = chaff_cloud.get_positions()

        # Calculate individual particle contributions
        rcs_values = []
        distances_from_center = []

        for i, particle in enumerate(chaff_cloud.particles):
            radar_vec = radar_position - particle.position
            radar_direction = radar_vec / np.linalg.norm(radar_vec)

            rcs = self.particle_rcs(particle, radar_direction)
            rcs_values.append(rcs)

            distance_from_center = np.linalg.norm(particle.position - cloud_center)
            distances_from_center.append(distance_from_center)

        rcs_values = np.array(rcs_values)
        distances_from_center = np.array(distances_from_center)

        # Find particles contributing significant RCS
        max_rcs = np.max(rcs_values)
        threshold_linear = max_rcs * 10 ** (threshold_db / 10)

        significant_particles = rcs_values > threshold_linear
        if np.any(significant_particles):
            effective_radius = np.percentile(
                distances_from_center[significant_particles], 90
            )
        else:
            effective_radius = chaff_cloud.get_spread()

        return effective_radius

    def doppler_spectrum(self, chaff_cloud: ChaffCloud,
                        radar_position: np.ndarray,
                        num_bins: int = 100) -> tuple:
        """
        Calculate Doppler spectrum of the chaff cloud.

        Args:
            chaff_cloud: ChaffCloud object
            radar_position: Position of radar
            num_bins: Number of Doppler bins

        Returns:
            Tuple of (doppler_frequencies, spectrum)
        """
        # Calculate radial velocities
        radial_velocities = []
        rcs_weights = []

        for particle in chaff_cloud.particles:
            radar_vec = radar_position - particle.position
            radar_distance = np.linalg.norm(radar_vec)

            if radar_distance > 0:
                radar_direction = radar_vec / radar_distance

                # Radial velocity (toward radar is positive)
                radial_vel = np.dot(particle.velocity, radar_direction)
                radial_velocities.append(radial_vel)

                # Weight by RCS
                rcs = self.particle_rcs(particle, radar_direction)
                rcs_weights.append(rcs)

        radial_velocities = np.array(radial_velocities)
        rcs_weights = np.array(rcs_weights)

        # Doppler frequency: f_d = 2 * v_r / lambda
        doppler_frequencies = 2 * radial_velocities / self.wavelength

        # Create histogram weighted by RCS
        hist, bin_edges = np.histogram(
            doppler_frequencies,
            bins=num_bins,
            weights=rcs_weights,
            density=True
        )

        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

        return bin_centers, hist
