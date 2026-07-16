"""Interfaces for converting sensor readings into display transforms."""

from abc import ABC, abstractmethod

import pandas as pd


class Algorithm(ABC):
    """Define the transform operations required by the simulation."""

    @abstractmethod
    def update_position(
        self, accelerometer_data: pd.Series
    ) -> tuple[float, float, float]:
        """Return the object's next XYZ position from accelerometer data."""
        pass

    @abstractmethod
    def update_rotation(
        self, gyroscope_data: pd.Series
    ) -> tuple[float, float, float]:
        """Return the object's next XYZ rotation from gyroscope data."""
        pass
