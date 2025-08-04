# mars_rover_simulation.py
from typing import List, Dict, Tuple
from enum import Enum
from dataclasses import dataclass


class TerrainType(str, Enum):
    EASY = 'E'
    ROUGH = 'R'
    CHARGING = 'C'
    ANOMALY = 'A'
    OUT_OF_BOUNDS = 'X'


class Direction(str, Enum):
    NORTH = 'N'
    EAST = 'E'
    SOUTH = 'S'
    WEST = 'W'


@dataclass
class RoverState:
    position: Tuple[int, int]
    direction: Direction
    power: int
    scientific_data: int = 0


class MarsRoverError(Exception):
    pass


class InvalidMapError(MarsRoverError):
    pass


class InvalidCommandError(MarsRoverError):
    pass


class MarsRover:
    POWER_COSTS = {
        TerrainType.EASY: 1,
        TerrainType.ROUGH: 2,
        TerrainType.CHARGING: 1,
        TerrainType.ANOMALY: 1,
    }

    VALID_COMMANDS = {'L', 'R', 'M', 'P'}

    def __init__(self,
                 plateau_map: List[List[str]],
                 initial_state: Dict,
                 max_power: int,
                 charging_rate: int,
                 command_sequence: str):
        self._validate_inputs(plateau_map, initial_state, max_power, charging_rate, command_sequence)

        self.map = plateau_map
        self.x, self.y = initial_state["position"]
        self.direction = initial_state["direction"]
        self.power = max_power
        self.max_power = max_power
        self.charging_rate = charging_rate
        self.command_sequence = command_sequence
        self.scientific_data = 0

        self.directions = [Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST]
        self.move_delta = {
            Direction.NORTH: (0, 1),
            Direction.EAST: (1, 0),
            Direction.SOUTH: (0, -1),
            Direction.WEST: (-1, 0)
        }

    def _validate_inputs(self, plateau_map, initial_state, max_power, charging_rate, command_sequence):
        if not plateau_map or not plateau_map[0]:
            raise InvalidMapError("Map cannot be empty")

        if not all(len(row) == len(plateau_map[0]) for row in plateau_map):
            raise InvalidMapError("Map must be rectangular")

        if not all(cell in TerrainType._value2member_map_ for row in plateau_map for cell in row):
            raise InvalidMapError("Invalid terrain type in map")

        if "position" not in initial_state or "direction" not in initial_state:
            raise ValueError("Initial state must contain position and direction")

        x, y = initial_state["position"]
        if not (0 <= y < len(plateau_map) and 0 <= x < len(plateau_map[0])):
            raise ValueError("Initial position out of bounds")

        if initial_state["direction"] not in Direction._value2member_map_:
            raise ValueError("Invalid initial direction")

        if max_power <= 0:
            raise ValueError("Max power must be positive")

        if charging_rate <= 0:
            raise ValueError("Charging rate must be positive")

        if not all(cmd in self.VALID_COMMANDS for cmd in command_sequence):
            raise InvalidCommandError("Invalid command in sequence")

        # Convert direction from string to Enum
        initial_state["direction"] = Direction(initial_state["direction"])

    def get_cell(self, x, y):
        if 0 <= y < len(self.map) and 0 <= x < len(self.map[0]):
            return self.map[y][x]
        return TerrainType.OUT_OF_BOUNDS

    def rotate(self, direction: str):
        idx = self.directions.index(self.direction)
        idx = (idx - 1) % 4 if direction == 'L' else (idx + 1) % 4
        self.direction = self.directions[idx]
        self.consume_power(1)

    def move(self):
        dx, dy = self.move_delta[self.direction]
        nx, ny = self.x + dx, self.y + dy
        terrain = self.get_cell(nx, ny)

        if terrain == TerrainType.OUT_OF_BOUNDS:
            return  # Don't move or consume power

        cost = self.POWER_COSTS.get(terrain, 1)
        self.consume_power(cost)

        if self.power >= 0:
            self.x, self.y = nx, ny
            if self.get_cell(self.x, self.y) == TerrainType.CHARGING:
                self.power += self.charging_rate
                self.power = min(self.power, self.max_power)

    def process_anomaly(self):
        if self.get_cell(self.x, self.y) == TerrainType.ANOMALY:
            self.consume_power(1)
            if self.power >= 0:
                self.scientific_data += 1

    def consume_power(self, amount: int):
        self.power -= amount

    def get_current_state(self) -> RoverState:
        return RoverState(
            position=(self.x, self.y),
            direction=self.direction,
            power=max(self.power, 0),
            scientific_data=self.scientific_data
        )

    def simulate(self) -> Dict:
        for cmd in self.command_sequence:
            if self.power <= 0:
                return self.build_output("Mission Failed: Power Depleted")

            if cmd in ('L', 'R'):
                self.rotate(cmd)
            elif cmd == 'M':
                self.move()
            elif cmd == 'P':
                self.process_anomaly()
                if self.power < 0:
                    return self.build_output("Mission Failed: Power Depleted During Anomaly Processing")

        status = "Mission Successful" if self.power >= 0 else "Mission Failed: Power Depleted"
        return self.build_output(status)

    def build_output(self, status: str) -> Dict:
        current_state = self.get_current_state()
        return {
            "final_state": {
                "position": [current_state.position[0], current_state.position[1]],
                "direction": current_state.direction.value,
                "power": current_state.power,
                "scientific_data": current_state.scientific_data
            },
            "status": status
        }


# Quick test
if __name__ == "__main__":
    test_case = {
        "plateau_map": [
            ["E", "R", "A"],
            ["C", "E", "R"],
            ["E", "A", "C"]
        ],
        "initial_state": {
            "position": [0, 0],
            "direction": "N"
        },
        "max_power": 10,
        "charging_rate": 2,
        "command_sequence": "MMRMPMP"
    }

    rover = MarsRover(**test_case)
    import json
    print(json.dumps(rover.simulate(), indent=2))
