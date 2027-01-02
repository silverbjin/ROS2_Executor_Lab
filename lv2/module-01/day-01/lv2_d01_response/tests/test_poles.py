import numpy as np

from core.poles import classify_poles, closed_loop_poles, second_order_poles


def test_second_order_poles_are_conjugates():
    poles = second_order_poles(omega_n=1.8, zeta=0.55)
    assert len(poles) == 2
    assert poles[0].real == np.conj(poles[1]).real
    assert poles[0].imag == -poles[1].imag


def test_stability_classification():
    assert classify_poles([-1.0, -2.0]) == "stable"
    assert classify_poles([0.0, -2.0]) == "marginally_stable"
    assert classify_poles([0.1, -2.0]) == "unstable"


def test_closed_loop_pole_count():
    assert len(closed_loop_poles(4.0)) == 3
