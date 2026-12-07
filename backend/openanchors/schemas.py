"""Pydantic schemas for the Anchor API (OGC GeoPose based)."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from .geo import validate_latitude, validate_longitude
from .geopose import (
    GeoPoseAngles,
    GeoPosePosition,
    GeoPoseQuaternion,
    geopose_to_dict,
    ypr_to_quaternion,
)

ContentType = Literal["text", "url", "model", "image", "audio", "other"]
Visibility = Literal["public", "private", "shared"]


class AnchorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field("", max_length=5000)
    content_type: ContentType = "text"
    content: str = Field("", max_length=10000)
    content_url: str = Field("", max_length=2048)
    tags: list[str] = Field(default_factory=list)
    visibility: Visibility = "public"
    created_by: str = Field("", max_length=200)


class AnchorCreate(AnchorBase):
    """Create an anchor. Pose may be given as quaternion or as YPR angles."""

    position: GeoPosePosition
    quaternion: GeoPoseQuaternion | None = None
    angles: GeoPoseAngles | None = None

    @field_validator("quaternion", mode="before")
    @classmethod
    def _default_quaternion(cls, value):
        return value

    def resolve_quaternion(self) -> GeoPoseQuaternion:
        if self.quaternion is not None:
            return self.quaternion
        if self.angles is not None:
            return ypr_to_quaternion(self.angles)
        return GeoPoseQuaternion()


class AnchorUpdate(BaseModel):
    """Partial update: every field is optional."""

    name: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = Field(None, max_length=5000)
    position: GeoPosePosition | None = None
    quaternion: GeoPoseQuaternion | None = None
    angles: GeoPoseAngles | None = None
    content_type: ContentType | None = None
    content: str | None = Field(None, max_length=10000)
    content_url: str | None = Field(None, max_length=2048)
    tags: list[str] | None = None
    visibility: Visibility | None = None


class AnchorOut(BaseModel):
    """An anchor as returned by the API, in OGC GeoPose form."""

    id: str
    name: str
    description: str
    geopose: dict
    content_type: str
    content: str
    content_url: str
    tags: list[str]
    visibility: str
    created_by: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_model(cls, anchor, form: str = "quaternion") -> AnchorOut:
        position = GeoPosePosition(
            lat=anchor.latitude, lon=anchor.longitude, h=anchor.altitude
        )
        quaternion = GeoPoseQuaternion(
            x=anchor.quat_x, y=anchor.quat_y, z=anchor.quat_z, w=anchor.quat_w
        )
        return cls(
            id=anchor.id,
            name=anchor.name,
            description=anchor.description,
            geopose=geopose_to_dict(position, quaternion, form),  # type: ignore[arg-type]
            content_type=anchor.content_type,
            content=anchor.content,
            content_url=anchor.content_url,
            tags=anchor.tags or [],
            visibility=anchor.visibility,
            created_by=anchor.created_by,
            created_at=anchor.created_at,
            updated_at=anchor.updated_at,
        )


class NearbyQuery(BaseModel):
    latitude: float
    longitude: float
    radius_m: float = Field(500.0, gt=0, le=100_000)

    @field_validator("latitude")
    @classmethod
    def _lat(cls, value: float) -> float:
        return validate_latitude(value)

    @field_validator("longitude")
    @classmethod
    def _lon(cls, value: float) -> float:
        return validate_longitude(value)


class LocalizeResponse(BaseModel):
    """Result of a visual-localization request (OGC GeoPose)."""

    status: Literal["localized", "not_configured", "failed"]
    geopose: dict | None = None
    confidence: float | None = None
    map_name: str | None = None
    detail: str = ""


class ScanOut(BaseModel):
    id: str
    filename: str
    size_bytes: int
    content_type: str
    map_name: str
    status: str
    note: str
    created_at: datetime

    model_config = {"from_attributes": True}
