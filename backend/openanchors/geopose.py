"""OGC GeoPose 1.0 data structures.

Open-Anchors speaks GeoPose (OGC 21-056) so anchors are interoperable with
any GeoPose-aware client. This module implements the two pose forms used
by the API:

* ``Basic-Quaternion`` — position (lat/lon/height, WGS-84) + unit
  quaternion (x, y, z, w).
* ``Basic-YPR`` — position + yaw/pitch/roll angles in degrees.

The API accepts either form on input and can serialise an anchor in
either form. Validation is strict: a quaternion must be (approximately)
unit length, and angles must be in their documented ranges.
"""

from __future__ import annotations

import math
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from .geo import validate_latitude, validate_longitude


class GeoPosePosition(BaseModel):
    """WGS-84 position: latitude/longitude in degrees, height in metres."""

    lat: float = Field(..., description="Latitude in degrees, [-90, 90].")
    lon: float = Field(..., description="Longitude in degrees, [-180, 180].")
    h: float = Field(0.0, description="Ellipsoidal height in metres.")

    @field_validator("lat")
    @classmethod
    def _lat(cls, value: float) -> float:
        return validate_latitude(value)

    @field_validator("lon")
    @classmethod
    def _lon(cls, value: float) -> float:
        return validate_longitude(value)


class GeoPoseQuaternion(BaseModel):
    """Unit quaternion (x, y, z, w) describing orientation."""

    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    w: float = 1.0

    @model_validator(mode="after")
    def _unit_length(self) -> GeoPoseQuaternion:
        norm = math.sqrt(self.x**2 + self.y**2 + self.z**2 + self.w**2)
        if not 0.999 <= norm <= 1.001:
            raise ValueError(f"quaternion must be unit length, got norm {norm:.4f}")
        return self


class GeoPoseAngles(BaseModel):
    """Yaw/pitch/roll in degrees (Basic-YPR form)."""

    yaw: float = Field(0.0, ge=-180.0, le=180.0)
    pitch: float = Field(0.0, ge=-90.0, le=90.0)
    roll: float = Field(0.0, ge=-180.0, le=180.0)


class GeoPoseQuaternionForm(BaseModel):
    """A GeoPose in Basic-Quaternion form (OGC GeoPose 1.0, section 8.2)."""

    position: GeoPosePosition
    quaternion: GeoPoseQuaternion = GeoPoseQuaternion()


class GeoPoseYPRForm(BaseModel):
    """A GeoPose in Basic-YPR form (OGC GeoPose 1.0, section 8.1)."""

    position: GeoPosePosition
    angles: GeoPoseAngles = GeoPoseAngles()


def ypr_to_quaternion(angles: GeoPoseAngles) -> GeoPoseQuaternion:
    """Convert yaw/pitch/roll (degrees, ZYX intrinsic) to a unit quaternion."""
    yaw, pitch, roll = (
        math.radians(angles.yaw),
        math.radians(angles.pitch),
        math.radians(angles.roll),
    )
    cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
    cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
    cr, sr = math.cos(roll / 2), math.sin(roll / 2)
    return GeoPoseQuaternion(
        x=sr * cp * cy - cr * sp * sy,
        y=cr * sp * cy + sr * cp * sy,
        z=cr * cp * sy - sr * sp * cy,
        w=cr * cp * cy + sr * sp * sy,
    )


def quaternion_to_ypr(quaternion: GeoPoseQuaternion) -> GeoPoseAngles:
    """Convert a unit quaternion to yaw/pitch/roll (degrees, ZYX intrinsic)."""
    x, y, z, w = quaternion.x, quaternion.y, quaternion.z, quaternion.w
    sinr_cosp = 2 * (w * x + y * z)
    cosr_cosp = 1 - 2 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)
    sinp = 2 * (w * y - z * x)
    pitch = math.asin(max(-1.0, min(1.0, sinp)))
    siny_cosp = 2 * (w * z + x * y)
    cosy_cosp = 1 - 2 * (y * y + z * z)
    yaw = math.atan2(siny_cosp, cosy_cosp)
    return GeoPoseAngles(
        yaw=math.degrees(yaw),
        pitch=math.degrees(pitch),
        roll=math.degrees(roll),
    )


PoseForm = Literal["quaternion", "ypr"]


def geopose_to_dict(
    position: GeoPosePosition,
    quaternion: GeoPoseQuaternion,
    form: PoseForm = "quaternion",
) -> dict:
    """Serialise a pose in the requested GeoPose form."""
    if form == "ypr":
        return {
            "position": position.model_dump(),
            "angles": quaternion_to_ypr(quaternion).model_dump(),
        }
    return {
        "position": position.model_dump(),
        "quaternion": quaternion.model_dump(),
    }
