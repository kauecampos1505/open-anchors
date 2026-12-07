"""Tests for OGC GeoPose validation and YPR <-> quaternion conversion."""

import math

import pytest

from openanchors.geopose import (
    GeoPoseAngles,
    GeoPosePosition,
    GeoPoseQuaternion,
    geopose_to_dict,
    quaternion_to_ypr,
    ypr_to_quaternion,
)


def test_position_rejects_out_of_range_coordinates():
    with pytest.raises(ValueError):
        GeoPosePosition(lat=91.0, lon=0.0, h=0.0)
    with pytest.raises(ValueError):
        GeoPosePosition(lat=0.0, lon=181.0, h=0.0)


def test_position_accepts_boundaries():
    pose = GeoPosePosition(lat=-90.0, lon=180.0, h=-10.0)
    assert pose.lat == -90.0 and pose.lon == 180.0


def test_quaternion_must_be_unit_length():
    with pytest.raises(ValueError):
        GeoPoseQuaternion(x=1.0, y=1.0, z=0.0, w=0.0)
    # Identity quaternion is fine.
    assert GeoPoseQuaternion().w == 1.0


def test_ypr_to_quaternion_and_back_roundtrips():
    angles = GeoPoseAngles(yaw=45.0, pitch=10.0, roll=-20.0)
    quaternion = ypr_to_quaternion(angles)
    assert math.isclose(
        math.sqrt(
            quaternion.x**2 + quaternion.y**2 + quaternion.z**2 + quaternion.w**2
        ),
        1.0,
        rel_tol=1e-9,
    )
    back = quaternion_to_ypr(quaternion)
    assert back.yaw == pytest.approx(45.0, abs=1e-9)
    assert back.pitch == pytest.approx(10.0, abs=1e-9)
    assert back.roll == pytest.approx(-20.0, abs=1e-9)


def test_geopose_to_dict_forms():
    position = GeoPosePosition(lat=1.0, lon=2.0, h=3.0)
    quaternion = GeoPoseQuaternion()
    as_quat = geopose_to_dict(position, quaternion, "quaternion")
    assert as_quat["quaternion"]["w"] == 1.0
    as_ypr = geopose_to_dict(position, quaternion, "ypr")
    assert as_ypr["angles"]["yaw"] == pytest.approx(0.0)
