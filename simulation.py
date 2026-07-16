"""Stream recorded sensor data into an interactive PyVista scene."""

import asyncio
from collections.abc import AsyncIterator
from typing import cast

import pandas as pd
import pyvista as pv

from Algorithms.Algorithm import Algorithm

# Load the recording once so each reset can replay the same in-memory data.
data = pd.read_csv('sensor_data.csv')


async def simulate_sensor_data() -> AsyncIterator[pd.Series]:
    """Yield recorded rows at a small interval to mimic live sensor input."""
    for _, row in data.iterrows():
        # Delay gives the renderer time to update between sensor readings.
        await asyncio.sleep(0.01)
        yield cast(pd.Series, row)


def reset_sensor_data() -> AsyncIterator[pd.Series]:
    """Create a fresh async iterator from the beginning of the dataset."""
    # A new generator starts iteration at row zero without reloading the CSV.
    return simulate_sensor_data()


async def simulation(data_algo: Algorithm) -> None:
    """Animate sensor data and draw the object's movement trail."""
    # Set up the scene before consuming data so the first sample has a target.
    plotter = pv.Plotter()
    cube = pv.Cube()

    actor = plotter.add_mesh(cube, color='blue', opacity=1.0)
    # The event safely communicates a GUI callback request to async code.
    reset_requested = asyncio.Event()

    def reset_sensor_data_iterator(state: bool) -> None:
        """Signal the data loop to stop its current pass and restart."""
        # PyVista invokes callback synchronously; it only sets state here.
        reset_requested.set()

    # Configure world axes and an initial camera view for the sensor space.
    pv.Plotter.show_grid(
        plotter,
        bounds=(-2, 2, -2, 2, 0, 12),
        xtitle="X",
        ytitle="Y",
        ztitle="Z",
    )
    pv.Plotter.reset_camera(plotter)

    # A checkbox provides a simple way to request replay from the UI thread.
    reset_button = pv.Plotter.add_checkbox_button_widget(
        plotter,
        callback=reset_sensor_data_iterator,
        position=(10, 10),
        size=30,
        color_on='gray',
        color_off='gray',
        border_size=1,
    )

    # Label the control so its purpose remains clear in the rendered window.
    reset_text = pv.Plotter.add_text(
        plotter,
        text="Reset Sensor Data",
        position=(50, 10),
        font_size=12,
        color='black',
    )

    # Keep the window open while the async loop feeds it new transforms.
    plotter.show(
        auto_close=False,
        interactive_update=True,
    )

    path_points = []
    while True:
        # Each outer pass creates a new iterator, replaying data after reset.
        async for sensor_data in reset_sensor_data():
            # Algorithm isolates sensor interpretation from visualization code.
            actor.position = data_algo.update_position(
                cast(pd.Series, sensor_data[['x', 'y', 'z']])
            )
            actor.orientation = data_algo.update_rotation(
                cast(pd.Series, sensor_data[['gyro_x', 'gyro_y', 'gyro_z']])
            )

            # Add the current location, then redraw the trail once it has an
            # actual line segment rather than only a single point.
            path_points.append(actor.position)
            if len(path_points) >= 2:
                trail = pv.MultipleLines(path_points)
                plotter.add_mesh(
                    trail,
                    name="trail",
                    color="red",
                    line_width=2,
                )

            # Render current transforms and process pending window events.
            plotter.render()
            plotter.update()

            if reset_requested.is_set():
                # Clear both event and trail before beginning the replay.
                reset_requested.clear()
                path_points.clear()
                break
        else:
            # Dataset ended normally; keep window responsive until reset.
            while not reset_requested.is_set():
                plotter.update()
                await asyncio.sleep(0.0083)
            reset_requested.clear()
            path_points.clear()
