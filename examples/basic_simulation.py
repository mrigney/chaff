"""
Basic chaff dispersion simulation example.

Demonstrates how to set up and run a simple chaff cloud simulation
with atmospheric effects and visualization.
"""

import sys
import os

# Add parent directory to path to import chaff_model
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
from chaff_model import ChaffCloud, Atmosphere, RCSCalculator, Simulation
from chaff_model.visualization import Visualizer
from chaff_model.atmosphere import create_wind_profile
import matplotlib.pyplot as plt


def main():
    """Run basic chaff dispersion simulation."""

    print("Chaff Dispersion Simulation")
    print("=" * 50)

    # Simulation parameters
    num_particles = 1000
    initial_altitude = 1000  # meters
    initial_position = np.array([0.0, 0.0, initial_altitude])
    initial_velocity = np.array([10.0, 0.0, 0.0])  # 10 m/s eastward (aircraft speed component)
    dispersion_velocity = 5.0  # m/s radial dispersion (reduced for stability)

    # Create chaff cloud
    print(f"\nInitializing chaff cloud with {num_particles} particles...")
    chaff_cloud = ChaffCloud(
        num_particles=num_particles,
        initial_position=initial_position,
        initial_velocity=initial_velocity,
        dispersion_velocity=dispersion_velocity,
    )

    # Create atmospheric model with logarithmic wind profile
    print("Setting up atmospheric model...")
    wind_profile = create_wind_profile(
        wind_speed_10m=10.0,  # 10 m/s wind at 10m height
        wind_direction=90.0,  # Eastward
        roughness_length=0.1,  # Grassland
    )

    atmosphere = Atmosphere(
        ground_level_temp=288.15,  # 15°C
        ground_level_pressure=101325,  # Sea level
        wind_function=wind_profile,
        turbulence_intensity=0.15,
    )

    # Create RCS calculator for X-band radar (10 GHz)
    print("Initializing RCS calculator...")
    radar_frequency = 10e9  # 10 GHz (X-band)
    rcs_calculator = RCSCalculator(frequency=radar_frequency)

    # Radar position (ground-based, 5 km away)
    radar_position = np.array([5000.0, 0.0, 0.0])

    # Create simulation
    print("Creating simulation...")
    simulation = Simulation(
        chaff_cloud=chaff_cloud,
        atmosphere=atmosphere,
        rcs_calculator=rcs_calculator,
        dt=0.05,  # 0.05 second time step (smaller for stability with light particles)
    )

    # Run simulation
    duration = 60.0  # 60 seconds
    save_interval = 1.0  # Save state every 1 second

    print(f"\nRunning simulation for {duration} seconds...")
    history = simulation.run(
        duration=duration,
        save_interval=save_interval,
        radar_position=radar_position,
    )

    print(f"Simulation complete! Saved {len(history)} time steps.")

    # Get summary statistics
    summary = simulation.get_summary()

    print("\n" + "=" * 50)
    print("SIMULATION SUMMARY")
    print("=" * 50)
    print(f"Total simulation time: {summary['total_time']:.2f} s")
    print(f"Number of particles: {summary['num_particles']}")
    print(f"\nCloud spread:")
    print(f"  Initial: {summary['initial_spread']:.2f} m")
    print(f"  Final: {summary['final_spread']:.2f} m")
    print(f"  Maximum: {summary['max_spread']:.2f} m")
    print(f"\nCloud drift:")
    print(f"  Distance: {summary['drift_distance']:.2f} m")
    print(f"  Direction: [{summary['drift_direction'][0]:.3f}, "
          f"{summary['drift_direction'][1]:.3f}, "
          f"{summary['drift_direction'][2]:.3f}]")

    if "initial_rcs_dbsm" in summary:
        print(f"\nRadar cross section:")
        print(f"  Initial: {summary['initial_rcs_dbsm']:.2f} dBsm")
        print(f"  Final: {summary['final_rcs_dbsm']:.2f} dBsm")
        print(f"  Maximum: {summary['max_rcs_dbsm']:.2f} dBsm")
        print(f"  Minimum: {summary['min_rcs_dbsm']:.2f} dBsm")

    # Visualization
    print("\n" + "=" * 50)
    print("Creating visualizations...")
    print("=" * 50)

    visualizer = Visualizer(history)

    # Create output directory if it doesn't exist
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'output')
    os.makedirs(output_dir, exist_ok=True)

    # Create comprehensive dashboard
    print("Generating summary dashboard...")
    fig = visualizer.plot_summary_dashboard(figsize=(16, 12))
    dashboard_path = os.path.join(output_dir, 'chaff_simulation_dashboard.png')
    plt.savefig(dashboard_path, dpi=150, bbox_inches='tight')
    print(f"Saved: {dashboard_path}")

    # Show plots
    print("\nDisplaying plots (close window to exit)...")
    plt.show()

    print("\nSimulation complete!")


if __name__ == "__main__":
    main()
