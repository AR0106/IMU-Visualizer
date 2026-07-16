"""Direct sensor-value mapping used by the initial visualization."""

from typing import cast

import pandas as pd

from .Algorithm import Algorithm


class Raw(Algorithm):
    """Use sensor readings directly, without filtering or integration."""

    def update_position(
        self, accelerometer_data: pd.Series
    ) -> tuple[float, float, float]:
        """Map accelerometer columns to the displayed XYZ position."""
        # Explicit conversion keeps the rendering API independent of pandas'
        # scalar types and makes the expected numeric output clear.
        return (
            float(cast(float, accelerometer_data['x'])),
            float(cast(float, accelerometer_data['y'])),
            float(cast(float, accelerometer_data['z'])),
        )

    def update_rotation(
        self, gyroscope_data: pd.Series
    ) -> tuple[float, float, float]:
        """Map gyroscope columns to the displayed XYZ rotation."""
        # Raw values are useful as a baseline; production algorithms may need
        # calibration, unit conversion, filtering, or integration here.
        return (
            float(cast(float, gyroscope_data['gyro_x'])),
            float(cast(float, gyroscope_data['gyro_y'])),
            float(cast(float, gyroscope_data['gyro_z'])),
        )
