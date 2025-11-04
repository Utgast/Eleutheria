"""Conftest for pytest configuration and shared fixtures."""

from pathlib import Path
from typing import Any, Generator

import numpy as np
import pytest


@pytest.fixture
def sample_2d_vector() -> np.ndarray:
    """Provide a sample 2D vector for testing."""
    return np.array([3.0, 4.0])


@pytest.fixture
def sample_3d_vector() -> np.ndarray:
    """Provide a sample 3D vector for testing."""
    return np.array([1.0, 2.0, 3.0])


@pytest.fixture
def sample_vector_list() -> list[np.ndarray]:
    """Provide a list of sample vectors for testing."""
    return [
        np.array([1.0, 0.0, 0.0]),
        np.array([0.0, 1.0, 0.0]),
        np.array([0.0, 0.0, 1.0]),
    ]


@pytest.fixture
def temp_data_file(tmp_path: Path) -> Generator[Path, None, None]:
    """Create a temporary data file for testing."""
    file_path = tmp_path / "test_data.csv"
    file_path.write_text("x,y,z\n1,2,3\n4,5,6\n")
    yield file_path
    # Cleanup handled by tmp_path


@pytest.fixture
def mock_geometry_data() -> dict[str, Any]:
    """Provide mock geometry data for testing."""
    return {
        "points": [
            {"x": 0.0, "y": 0.0, "z": 0.0},
            {"x": 1.0, "y": 0.0, "z": 0.0},
            {"x": 0.0, "y": 1.0, "z": 0.0},
        ],
        "vectors": [
            {"x": 1.0, "y": 0.0, "z": 0.0},
            {"x": 0.0, "y": 1.0, "z": 0.0},
        ],
    }


@pytest.fixture(autouse=True)
def reset_matplotlib():
    """Reset matplotlib state between tests."""
    import matplotlib.pyplot as plt
    
    yield
    plt.close("all")
