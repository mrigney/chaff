# Chaff Dispersion Model

A comprehensive Python package for modeling chaff particle dispersion in the atmosphere, including particle dynamics, atmospheric effects, radar cross-section calculations, and visualization.

## Features

- **Particle Dynamics**: Realistic modeling of individual chaff particles with drag, gravity, and aerodynamic effects
- **Atmospheric Effects**: ISA standard atmosphere model with temperature, pressure, and density variations
- **Wind Modeling**: Logarithmic wind profiles with customizable parameters
- **Turbulence**: Stochastic turbulence effects on particle motion
- **Radar Cross Section**: RCS calculations for individual particles and chaff clouds
- **Doppler Analysis**: Doppler spectrum calculation for radar signatures
- **Visualization**: 2D and 3D plotting of particle clouds, trajectories, and RCS evolution

## Installation

### Requirements

- Python >= 3.8
- NumPy >= 1.24.0
- SciPy >= 1.10.0
- Matplotlib >= 3.7.0

### Install dependencies

```bash
pip install -r requirements.txt
```

### Install the package

```bash
pip install -e .
```

## Quick Start

```python
import numpy as np
from chaff_model import ChaffCloud, Atmosphere, RCSCalculator, Simulation
from chaff_model.atmosphere import create_wind_profile
from chaff_model.visualization import Visualizer
import matplotlib.pyplot as plt

# Create chaff cloud (1000 particles at 1km altitude)
chaff_cloud = ChaffCloud(
    num_particles=1000,
    initial_position=np.array([0.0, 0.0, 1000.0]),
    initial_velocity=np.array([50.0, 0.0, 0.0]),
    dispersion_velocity=15.0,
)

# Set up atmosphere with wind profile
wind_profile = create_wind_profile(
    wind_speed_10m=10.0,
    wind_direction=90.0,
    roughness_length=0.1,
)

atmosphere = Atmosphere(
    wind_function=wind_profile,
    turbulence_intensity=0.15,
)

# Create RCS calculator (X-band radar)
rcs_calculator = RCSCalculator(frequency=10e9)
radar_position = np.array([5000.0, 0.0, 0.0])

# Run simulation
simulation = Simulation(chaff_cloud, atmosphere, rcs_calculator, dt=0.1)
history = simulation.run(duration=60.0, save_interval=1.0, radar_position=radar_position)

# Visualize results
visualizer = Visualizer(history)
visualizer.plot_summary_dashboard()
plt.show()
```

## Examples

See the `examples/` directory for complete examples:

- `basic_simulation.py`: Basic chaff dispersion simulation with visualization

Run an example:

```bash
python examples/basic_simulation.py
```

## Module Overview

### `chaff_model.particle`

Handles particle physics and dynamics:

- `Particle`: Individual chaff particle with position, velocity, mass, and orientation
- `ChaffCloud`: Collection of particles with collective properties

Key methods:
- `Particle.update()`: Update particle state based on forces
- `ChaffCloud.get_positions()`: Get all particle positions
- `ChaffCloud.get_spread()`: Calculate RMS cloud spread

### `chaff_model.atmosphere`

Atmospheric modeling:

- `Atmosphere`: ISA standard atmosphere with wind and turbulence
- `create_wind_profile()`: Generate logarithmic wind profile

Key methods:
- `Atmosphere.density()`: Air density at altitude
- `Atmosphere.wind_velocity()`: Wind velocity at position
- `Atmosphere.get_properties()`: All atmospheric properties

### `chaff_model.rcs`

Radar cross-section calculations:

- `RCSCalculator`: Calculate RCS for particles and clouds

Key methods:
- `particle_rcs()`: RCS of single particle
- `cloud_rcs()`: Total cloud RCS
- `doppler_spectrum()`: Doppler frequency spectrum
- `rcs_dbsm()`: Convert RCS to dBsm

### `chaff_model.simulation`

Simulation orchestration:

- `Simulation`: Main simulation class

Key methods:
- `run()`: Execute simulation for specified duration
- `get_summary()`: Get summary statistics
- `step()`: Advance by one time step

### `chaff_model.visualization`

Plotting and visualization:

- `Visualizer`: Create plots from simulation history

Key methods:
- `plot_cloud_3d()`: 3D scatter plot of particles
- `plot_spread_vs_time()`: Cloud spread evolution
- `plot_rcs_vs_time()`: RCS evolution
- `plot_summary_dashboard()`: Comprehensive multi-plot dashboard
- `create_animation_3d()`: Animated 3D visualization

## Physical Models

### Particle Dynamics

Chaff particles are modeled as thin cylindrical dipoles with:
- Length: 25mm (default, half-wavelength at X-band)
- Diameter: 25 micrometers
- Mass: 1 microgram

Forces include:
- Aerodynamic drag (Reynolds number dependent)
- Gravity
- Simplified tumbling motion

### Atmospheric Model

Uses ISA (International Standard Atmosphere):
- Temperature lapse rate: -6.5 K/km (troposphere)
- Barometric pressure formula
- Air density from ideal gas law
- Sutherland's formula for viscosity

### Wind Profile

Logarithmic boundary layer profile:
```
u(z) = (u* / κ) * ln(z / z0)
```
where:
- u*: friction velocity
- κ: von Karman constant (0.4)
- z0: roughness length

### Radar Cross Section

Thin dipole approximation:
- Maximum RCS at resonance (L = λ/2)
- Angular dependence (dipole radiation pattern)
- Coherent and incoherent scattering options

## Project Structure

```
chaff_dispersion/
├── src/
│   └── chaff_model/
│       ├── __init__.py
│       ├── particle.py          # Particle dynamics
│       ├── atmosphere.py        # Atmospheric models
│       ├── rcs.py               # Radar cross section
│       ├── simulation.py        # Simulation orchestration
│       └── visualization.py     # Plotting tools
├── examples/
│   └── basic_simulation.py
├── tests/                        # Unit tests (to be added)
├── docs/                         # Documentation
├── requirements.txt
├── setup.py
└── README.md
```

## Future Enhancements

Potential additions:
- Multi-spectral RCS (different radar bands)
- Advanced particle shapes (flat plates, corners)
- Electromagnetic polarization effects
- Particle-particle interactions
- GPU acceleration for large particle counts
- Machine learning for rapid RCS approximation
- Export to standard radar simulation formats

## License

MIT License

## Contributing

Contributions welcome! Please open an issue or pull request.

## References

- Skolnik, M. I. "Radar Handbook" (3rd Edition)
- International Standard Atmosphere (ISO 2533:1975)
- Reynolds number drag correlations for cylinders
- Thin wire antenna theory for RCS calculations
