from mars_rover.simulation import MarsRover

# Create a simple 3x3 map with different terrains
# E = Easy terrain (costs 1 power)
# R = Rough terrain (costs 2 power)
# C = Charging station (recharges rover)
# A = Anomaly (can be analyzed for science data)
map = [
    ["E", "R", "A"],  # Top row
    ["C", "E", "R"],  # Middle row
    ["E", "A", "C"]   # Bottom row
]

# Start the rover at position [0, 0] (bottom-left), facing North
rover = MarsRover(
    plateau_map=map,
    initial_state={"position": [0, 0], "direction": "N"},
    max_power=10,
    charging_rate=2,
    # Move forward twice, turn right, move forward, process anomaly
    command_sequence="MMRMP"
)

# Run the simulation
result = rover.simulate()

# Print the results in a nice format
print("\n=== Mars Rover Mission Results ===")
print(f"Final Position: {result['final_state']['position']}")
print(f"Final Direction: {result['final_state']['direction']}")
print(f"Power Remaining: {result['final_state']['power']}")
print(f"Scientific Data Collected: {result['final_state']['scientific_data']}")
print(f"Mission Status: {result['status']}")
print("===============================\n") 