"""Test suite for vector operations."""

import numpy as np
import pytest
from numpy.testing import assert_array_almost_equal


class TestVectorOperations:
    """Test cases for basic vector operations."""

    def test_vector_addition(self, sample_3d_vector: np.ndarray) -> None:
        """Test vector addition."""
        v1 = sample_3d_vector
        v2 = np.array([1.0, 1.0, 1.0])
        result = v1 + v2
        expected = np.array([2.0, 3.0, 4.0])
        assert_array_almost_equal(result, expected)

    def test_vector_magnitude(self, sample_2d_vector: np.ndarray) -> None:
        """Test vector magnitude calculation."""
        magnitude = np.linalg.norm(sample_2d_vector)
        assert magnitude == pytest.approx(5.0)

    def test_dot_product(self, sample_3d_vector: np.ndarray) -> None:
        """Test dot product calculation."""
        v1 = sample_3d_vector
        v2 = np.array([2.0, 2.0, 2.0])
        result = np.dot(v1, v2)
        expected = 12.0
        assert result == pytest.approx(expected)

    def test_cross_product(self) -> None:
        """Test cross product calculation."""
        v1 = np.array([1.0, 0.0, 0.0])
        v2 = np.array([0.0, 1.0, 0.0])
        result = np.cross(v1, v2)
        expected = np.array([0.0, 0.0, 1.0])
        assert_array_almost_equal(result, expected)

    def test_vector_normalization(self, sample_3d_vector: np.ndarray) -> None:
        """Test vector normalization."""
        normalized = sample_3d_vector / np.linalg.norm(sample_3d_vector)
        magnitude = np.linalg.norm(normalized)
        assert magnitude == pytest.approx(1.0)


class TestGeometricValidation:
    """Test cases for geometric validation."""

    @pytest.mark.parametrize(
        "vector,expected_valid",
        [
            (np.array([1.0, 2.0, 3.0]), True),
            (np.array([0.0, 0.0, 0.0]), True),
            (np.array([np.inf, 1.0, 2.0]), False),
            (np.array([np.nan, 1.0, 2.0]), False),
        ],
    )
    def test_vector_validity(self, vector: np.ndarray, expected_valid: bool) -> None:
        """Test vector validity checking."""
        is_valid = not (np.isnan(vector).any() or np.isinf(vector).any())
        assert is_valid == expected_valid

    def test_orthogonality(self) -> None:
        """Test orthogonality check."""
        v1 = np.array([1.0, 0.0, 0.0])
        v2 = np.array([0.0, 1.0, 0.0])
        dot_product = np.dot(v1, v2)
        assert dot_product == pytest.approx(0.0)


@pytest.mark.integration
class TestIntegrationScenarios:
    """Integration tests for complex scenarios."""

    def test_complete_geometric_pipeline(
        self, sample_vector_list: list[np.ndarray]
    ) -> None:
        """Test complete geometric processing pipeline."""
        # Calculate centroid
        centroid = np.mean(sample_vector_list, axis=0)
        expected_centroid = np.array([1.0 / 3, 1.0 / 3, 1.0 / 3])
        assert_array_almost_equal(centroid, expected_centroid)

        # Verify unit vectors
        for vec in sample_vector_list:
            magnitude = np.linalg.norm(vec)
            assert magnitude == pytest.approx(1.0)
