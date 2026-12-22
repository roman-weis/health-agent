import pytest

from health_agent.analytics.body_metrics import compute_body_mass_index


def test_bmi_matches_hand_calculation():
    assert compute_body_mass_index(weight_kg=80, height_m=1.80) == pytest.approx(
        24.69, abs=0.01
    )
