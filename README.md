# Mars Rover Simulation

A Python simulation of a Mars Rover that navigates different terrains, manages power consumption, and collects scientific data.

## Features

- Terrain-based navigation (Easy, Rough, Charging stations, Anomalies)
- Power management system with charging stations
- Scientific data collection from anomalies
- Command sequence execution (Move, Rotate, Process)
- Comprehensive error handling and input validation

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/mars-rover-simulation.git
cd mars-rover-simulation

# Create and activate a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install the package in development mode
pip install -e ".[dev]"
```

## Usage

Basic usage example:

```python
from mars_rover.simulation import MarsRover

# Define the Mars terrain map
plateau_map = [
    ["E", "R", "A"],  # E: Easy terrain, R: Rough terrain, A: Anomaly
    ["C", "E", "R"],  # C: Charging station
    ["E", "A", "C"]
]

# Initial rover state
initial_state = {
    "position": [0, 0],
    "direction": "N"  # N: North, E: East, S: South, W: West
}

# Create and run the simulation
rover = MarsRover(
    plateau_map=plateau_map,
    initial_state=initial_state,
    max_power=10,
    charging_rate=2,
    command_sequence="MMRMMLPMMR"
)

# Run the simulation
result = rover.simulate()
print(result)
```

## Terrain Types

- `E`: Easy terrain (power cost: 1)
- `R`: Rough terrain (power cost: 2)
- `C`: Charging station (recharges rover)
- `A`: Anomaly (can be processed for scientific data)
- `X`: Out of bounds/impassable

## Commands

- `M`: Move forward one cell
- `L`: Rotate left 90 degrees
- `R`: Rotate right 90 degrees
- `P`: Process anomaly (if present at current location)

## Development

```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=mars_rover

# Format code
black src tests

# Type checking
mypy src tests

# Lint code
pylint src tests
```

## License

This project is licensed under the MIT License - see the LICENSE file for details. 