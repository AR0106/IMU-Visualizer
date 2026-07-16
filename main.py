"""Application entry point for the sensor-mapping visualization."""

import asyncio

from Algorithms.Raw import Raw
from simulation import simulation


async def main() -> None:
    """Create the sensor-data algorithm and start the visualization loop."""
    # Keep algorithm selection in one place so another implementation can be
    # swapped in without changing the simulation or rendering code.
    data_algo = Raw()

    # The simulation owns the asynchronous sensor stream and PyVista window.
    await simulation(data_algo)


if __name__ == "__main__":
    # Run the async entry point when this module is launched as a script.
    asyncio.run(main())
