"""Regression tests for absorbing-boundary input validation (audit defect D-P2-2).

Before the guard, ``boundary_width=0`` produced a mask containing NaN (0/0 in the
transition ratios), a negative width produced an all-zero mask that silently deleted the
entire state, and ``order <= 0`` silently degraded to the cubic profile.

These tests pin the new contract: invalid arguments raise, valid arguments are unchanged.
"""
import numpy as np
import pytest

from quantumlab.core.absorbing_boundary import AbsorbingBoundaryLayer
from quantumlab.core.grid import Grid1D, Grid2D, Grid3D


GRIDS = [
    Grid1D(32, -10.0, 10.0),
    Grid2D(16, -10.0, 10.0, 16, -10.0, 10.0),
    Grid3D(8, -10.0, 10.0, 8, -10.0, 10.0, 8, -10.0, 10.0),
]


# ---------------------------------------------------------------------------
# Invalid boundary_width must raise, not produce NaN / all-zero masks
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bw", [0.0, -0.0, -1.0, -10.0])
def test_non_positive_boundary_width_raises(bw):
    for grid in GRIDS:
        with pytest.raises(ValueError, match="boundary_width"):
            AbsorbingBoundaryLayer(grid, bw)


@pytest.mark.parametrize("bw", [float("inf"), float("-inf"), float("nan")])
def test_non_finite_boundary_width_raises(bw):
    for grid in GRIDS:
        with pytest.raises(ValueError, match="boundary_width"):
            AbsorbingBoundaryLayer(grid, bw)


@pytest.mark.parametrize("bw", ["3.0", None, object()])
def test_non_numeric_boundary_width_raises_type(bw):
    with pytest.raises(TypeError, match="boundary_width"):
        AbsorbingBoundaryLayer(GRIDS[0], bw)


# ---------------------------------------------------------------------------
# Invalid order must raise, not silently degrade
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("order", [0, -1, -5])
def test_non_positive_order_raises(order):
    for grid in GRIDS:
        with pytest.raises(ValueError, match="order"):
            AbsorbingBoundaryLayer(grid, 3.0, order=order)


@pytest.mark.parametrize("order", [3.5, "3", None])
def test_non_integer_order_raises_type(order):
    with pytest.raises(TypeError, match="order"):
        AbsorbingBoundaryLayer(GRIDS[0], 3.0, order=order)


# ---------------------------------------------------------------------------
# Valid arguments keep their previous behaviour
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("grid", GRIDS, ids=["1d", "2d", "3d"])
@pytest.mark.parametrize("order", [1, 3, 4, 6])
def test_valid_arguments_build_a_clean_mask(grid, order):
    abl = AbsorbingBoundaryLayer(grid, 3.0, order=order)
    assert abl.mask.shape == grid.shape
    assert np.all(np.isfinite(abl.mask)), "mask must never contain NaN or inf"
    assert abl.mask.min() >= 0.0
    assert abl.mask.max() <= 1.0


def test_interior_is_unity_and_edges_are_absorbed():
    grid = Grid1D(64, -20.0, 20.0)
    abl = AbsorbingBoundaryLayer(grid, boundary_width=4.0, order=3)
    centre = grid.N // 2
    assert abl.mask[centre] == pytest.approx(1.0, abs=1e-12)
    # x[0] is exactly on the left edge -> mask 0; x[-1] is one dx inside the
    # right edge (endpoint=False), so it is strongly attenuated but not exactly 0.
    assert abl.mask[0] == pytest.approx(0.0, abs=1e-12)
    assert abl.mask[-1] < 0.1


def test_mask_is_monotone_from_edge_to_interior():
    grid = Grid1D(64, -20.0, 20.0)
    abl = AbsorbingBoundaryLayer(grid, boundary_width=5.0, order=3)
    left = abl.mask[: grid.N // 2]
    assert np.all(np.diff(left) >= -1e-15), "left half must rise monotonically toward the interior"


def test_absorber_still_removes_probability():
    """The ABL is a deliberate absorber; validation must not have changed that."""
    from quantumlab.core.wavefunction import WaveFunction1D
    grid = Grid1D(64, -20.0, 20.0)
    wf = WaveFunction1D.gaussian(grid, x0=15.0, k0=0.0, sigma=1.0)
    before = wf.norm()
    AbsorbingBoundaryLayer(grid, boundary_width=4.0, order=3).apply(wf)
    assert wf.norm() < before


# ---------------------------------------------------------------------------
# Numpy scalar arguments are accepted (they are Real / Integral)
# ---------------------------------------------------------------------------

def test_numpy_scalar_arguments_are_accepted():
    abl = AbsorbingBoundaryLayer(GRIDS[0], np.float64(3.0), order=np.int64(3))
    assert abl.mask.shape == GRIDS[0].shape
    assert abl.boundary_width == 3.0
    assert abl.order == 3
