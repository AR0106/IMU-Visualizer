# Sensor Mapping

Interactive 3D visualization of recorded sensor data. The application replays rows from `sensor_data.csv`, moves a cube through the scene, applies gyroscope values to its orientation, and draws a red trail showing its path.

## Requirements

- Python 3.13 or newer
- [`uv`](https://docs.astral.sh/uv/) recommended for environment and dependency management
- A graphical environment capable of opening a PyVista window

Dependencies are declared in `pyproject.toml` and locked in `uv.lock`:

- `pandas` — load and iterate through recorded sensor data
- `pyvista` — render the interactive 3D scene
- `numpy` — numerical dependency used by the visualization stack

## Run the application

From the project root:

```bash
uv sync
uv run python main.py
```

Without `uv`, install the project dependencies in an existing Python 3.13+ environment, then run:

```bash
python main.py
```

The application opens an interactive PyVista window. Close the window to exit the process.

## Controls and visualization

- **Blue cube** — current sensor-mapped object
- **Red line** — position history for the current playback pass
- **Reset Sensor Data** checkbox — restart playback from the first CSV row and clear the trail
- **X, Y, Z axes** — scene coordinates; bounds are configured in `simulation.py`

Sensor rows replay at approximately 100 Hz. After the final row, the window remains responsive and waits for a reset request.

## Input data

The default recording is `sensor_data.csv`. It must include these columns:

| Column | Purpose |
| --- | --- |
| `timestamp` | Sample time, currently retained as recording metadata |
| `x`, `y`, `z` | Position values used by the default `Raw` algorithm |
| `accel_x`, `accel_y`, `accel_z` | Accelerometer values available for future algorithms |
| `gyro_x`, `gyro_y`, `gyro_z` | Rotation values used by the default `Raw` algorithm |

Rows are loaded when `simulation.py` is imported, so the application expects `sensor_data.csv` in the project working directory.

## Project structure

```text
.
├── Algorithms/
│   ├── Algorithm.py    # Abstract algorithm interface
│   └── Raw.py          # Direct sensor-to-transform mapping
├── main.py             # Application entry point
├── simulation.py       # CSV replay and PyVista rendering loop
├── sensor_data.csv     # Recorded sensor samples
├── pyproject.toml      # Project metadata and dependencies
└── uv.lock             # Locked dependency versions
```

## Architecture

`main.py` selects an implementation of `Algorithm` and passes it to `simulation()`. The simulation layer owns data replay and rendering, while the algorithm layer translates each sensor row into a position and rotation:

```text
sensor_data.csv
      │
      ▼
async sensor stream ──► Algorithm.update_position()
                   └──► Algorithm.update_rotation()
                              │
                              ▼
                       PyVista cube + trail
```

To add a new mapping or filtering strategy:

1. Create a class in `Algorithms/` that inherits from `Algorithm`.
2. Implement `update_position()` and `update_rotation()`.
3. Select the new class in `main.py` instead of `Raw`.

## Current limitations

- `Raw` passes values through directly; it does not calibrate, filter, integrate, or fuse sensor readings.
- The default position mapping uses `x`, `y`, and `z`, not `accel_x`, `accel_y`, and `accel_z`.
- The CSV path is relative to the current working directory.
- No automated test suite is included yet.
