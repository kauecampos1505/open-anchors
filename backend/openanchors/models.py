"""SQLAlchemy models: anchors and uploaded scans (maps)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Anchor(Base):
    """A persistent AR anchor: a named GeoPose plus optional content."""

    __tablename__ = "anchors"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    # WGS-84 position (OGC GeoPose).
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    altitude: Mapped[float] = mapped_column(Float, default=0.0)
    # Orientation as a unit quaternion (x, y, z, w).
    quat_x: Mapped[float] = mapped_column(Float, default=0.0)
    quat_y: Mapped[float] = mapped_column(Float, default=0.0)
    quat_z: Mapped[float] = mapped_column(Float, default=0.0)
    quat_w: Mapped[float] = mapped_column(Float, default=1.0)
    # Optional payload: what the anchor shows (text, URL, 3D model...).
    content_type: Mapped[str] = mapped_column(String(50), default="text")
    content: Mapped[str] = mapped_column(Text, default="")
    content_url: Mapped[str] = mapped_column(String(2048), default="")
    tags: Mapped[list] = mapped_column(JSON, default=list)
    visibility: Mapped[str] = mapped_column(String(20), default="public")
    created_by: Mapped[str] = mapped_column(String(200), default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )


class Scan(Base):
    """An uploaded scan (photos / point cloud) used to build a VPS map.

    The scan file itself lives on disk under ``data/scans/``; this row is
    its metadata. Building a localizable map from a scan requires the
    optional OpenVPS/HLOC integration (see ``hloc.py``).
    """

    __tablename__ = "scans"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    filename: Mapped[str] = mapped_column(String(500), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(1000), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), default="")
    map_name: Mapped[str] = mapped_column(String(200), default="default")
    status: Mapped[str] = mapped_column(String(20), default="uploaded")
    note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
