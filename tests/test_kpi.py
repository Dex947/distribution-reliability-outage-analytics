"""Tests for KPI calculation modules."""

import pandas as pd
import pytest

from src.kpi import (
    calculate_all_kpis,
    calculate_caidi,
    calculate_saidi,
    calculate_saifi,
    classify_outage_type,
)


@pytest.fixture
def sample_events():
    """Create sample outage events for testing."""
    return pd.DataFrame(
        {
            "event_id": ["E1", "E2", "E3", "E4"],
            "duration_minutes": [10, 60, 120, 3],
            "customers_affected": [100, 500, 1000, 50],
            "feeder_id": ["F1", "F1", "F2", "F2"],
        }
    )


def test_classify_outage_type(sample_events):
    """Test outage type classification."""
    outage_types = classify_outage_type(sample_events["duration_minutes"], momentary_threshold=5)

    assert outage_types[0] == "sustained"  # 10 min
    assert outage_types[1] == "sustained"  # 60 min
    assert outage_types[2] == "sustained"  # 120 min
    assert outage_types[3] == "momentary"  # 3 min


def test_calculate_saidi(sample_events):
    """Test SAIDI calculation."""
    customer_base = 1000

    saidi = calculate_saidi(sample_events, customer_base=customer_base)

    # Expected: (10*100 + 60*500 + 120*1000 + 3*50) / 1000 = 151.15 minutes
    expected_saidi = (10 * 100 + 60 * 500 + 120 * 1000 + 3 * 50) / 1000

    assert saidi["saidi_minutes"].values[0] == pytest.approx(expected_saidi)


def test_calculate_saifi(sample_events):
    """Test SAIFI calculation."""
    customer_base = 1000

    saifi = calculate_saifi(sample_events, customer_base=customer_base)

    # Expected: (100 + 500 + 1000 + 50) / 1000 = 1.65 interruptions
    expected_saifi = (100 + 500 + 1000 + 50) / 1000

    assert saifi["saifi"].values[0] == pytest.approx(expected_saifi)


def test_calculate_caidi(sample_events):
    """Test CAIDI calculation."""
    customer_base = 1000

    saidi = calculate_saidi(sample_events, customer_base=customer_base)
    saifi = calculate_saifi(sample_events, customer_base=customer_base)
    caidi = calculate_caidi(saidi, saifi)

    # Expected: SAIDI / SAIFI
    expected_caidi = saidi["saidi_minutes"].values[0] / saifi["saifi"].values[0]

    assert caidi["caidi_minutes"].values[0] == pytest.approx(expected_caidi)


def test_calculate_all_kpis(sample_events):
    """Test combined KPI calculation."""
    customer_base = 1000

    kpis = calculate_all_kpis(sample_events, customer_base=customer_base, exclude_momentary=False)

    assert "saidi_minutes" in kpis.columns
    assert "saifi" in kpis.columns
    assert "caidi_minutes" in kpis.columns
    assert len(kpis) == 1  # One row for overall


def test_calculate_kpis_by_feeder(sample_events):
    """Test KPI calculation grouped by feeder."""
    customer_base = 500  # Per feeder

    kpis = calculate_all_kpis(
        sample_events, customer_base=customer_base, groupby_cols=["feeder_id"], exclude_momentary=False
    )

    assert len(kpis) == 2  # Two feeders
    assert "feeder_id" in kpis.columns


def test_exclude_momentary_outages(sample_events):
    """Test that momentary outages are excluded when specified."""
    customer_base = 1000

    kpis_all = calculate_all_kpis(sample_events, customer_base=customer_base, exclude_momentary=False)

    kpis_sustained = calculate_all_kpis(sample_events, customer_base=customer_base, exclude_momentary=True)

    # SAIDI should be lower when excluding momentary events
    assert kpis_sustained["saidi_minutes"].values[0] < kpis_all["saidi_minutes"].values[0]
