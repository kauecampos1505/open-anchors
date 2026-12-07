"""Anchor CRUD + proximity search (OGC GeoPose)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..geo import bounding_box, haversine_m
from ..geopose import GeoPosePosition, GeoPoseQuaternion, ypr_to_quaternion
from ..models import Anchor
from ..schemas import AnchorCreate, AnchorOut, AnchorUpdate
from ..websocket import manager

router = APIRouter(prefix="/api/v1/anchors", tags=["anchors"])


def _pose_form(form: str) -> str:
    if form not in ("quaternion", "ypr"):
        raise HTTPException(
            status_code=400,
            detail="form must be 'quaternion' or 'ypr'",
        )
    return form


@router.post("", response_model=AnchorOut, status_code=201)
async def create_anchor(
    payload: AnchorCreate,
    form: str = Query("quaternion"),
    db: Session = Depends(get_db),
):
    quaternion = payload.resolve_quaternion()
    anchor = Anchor(
        name=payload.name,
        description=payload.description,
        latitude=payload.position.lat,
        longitude=payload.position.lon,
        altitude=payload.position.h,
        quat_x=quaternion.x,
        quat_y=quaternion.y,
        quat_z=quaternion.z,
        quat_w=quaternion.w,
        content_type=payload.content_type,
        content=payload.content,
        content_url=payload.content_url,
        tags=payload.tags,
        visibility=payload.visibility,
        created_by=payload.created_by,
    )
    db.add(anchor)
    db.commit()
    db.refresh(anchor)
    out = AnchorOut.from_model(anchor, _pose_form(form))
    await manager.broadcast_anchor_event("anchor.created", out.model_dump(mode="json"))
    return out


@router.get("", response_model=list[AnchorOut])
def list_anchors(
    form: str = Query("quaternion"),
    tag: str | None = Query(None),
    visibility: str | None = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Anchor).order_by(Anchor.created_at.desc())
    if visibility:
        query = query.filter(Anchor.visibility == visibility)
    anchors = query.offset(offset).limit(limit).all()
    if tag:
        anchors = [a for a in anchors if tag in (a.tags or [])]
    pose_form = _pose_form(form)
    return [AnchorOut.from_model(a, pose_form) for a in anchors]


@router.get("/nearby", response_model=list[AnchorOut])
def nearby_anchors(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    radius_m: float = Query(500.0, gt=0, le=100_000),
    form: str = Query("quaternion"),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Anchors within ``radius_m`` metres of (lat, lon), nearest first."""
    min_lat, max_lat, min_lon, max_lon = bounding_box(lat, lon, radius_m)
    candidates = (
        db.query(Anchor)
        .filter(
            Anchor.latitude.between(min_lat, max_lat),
            Anchor.longitude.between(min_lon, max_lon),
        )
        .all()
    )
    scored = [(haversine_m(lat, lon, a.latitude, a.longitude), a) for a in candidates]
    scored = [(d, a) for d, a in scored if d <= radius_m]
    scored.sort(key=lambda item: item[0])
    pose_form = _pose_form(form)
    return [AnchorOut.from_model(a, pose_form) for _, a in scored[:limit]]


@router.get("/{anchor_id}", response_model=AnchorOut)
def get_anchor(
    anchor_id: str,
    form: str = Query("quaternion"),
    db: Session = Depends(get_db),
):
    anchor = db.get(Anchor, anchor_id)
    if anchor is None:
        raise HTTPException(status_code=404, detail="anchor not found")
    return AnchorOut.from_model(anchor, _pose_form(form))


@router.put("/{anchor_id}", response_model=AnchorOut)
async def update_anchor(
    anchor_id: str,
    payload: AnchorUpdate,
    form: str = Query("quaternion"),
    db: Session = Depends(get_db),
):
    anchor = db.get(Anchor, anchor_id)
    if anchor is None:
        raise HTTPException(status_code=404, detail="anchor not found")
    data = payload.model_dump(exclude_unset=True)
    if "position" in data and data["position"] is not None:
        position = GeoPosePosition(**data.pop("position"))
        anchor.latitude = position.lat
        anchor.longitude = position.lon
        anchor.altitude = position.h
    quaternion = None
    if data.get("quaternion") is not None:
        quaternion = GeoPoseQuaternion(**data.pop("quaternion"))
    elif data.get("angles") is not None:
        from ..geopose import GeoPoseAngles

        quaternion = ypr_to_quaternion(GeoPoseAngles(**data.pop("angles")))
    else:
        data.pop("quaternion", None)
        data.pop("angles", None)
    if quaternion is not None:
        anchor.quat_x, anchor.quat_y = quaternion.x, quaternion.y
        anchor.quat_z, anchor.quat_w = quaternion.z, quaternion.w
    for field, value in data.items():
        setattr(anchor, field, value)
    db.commit()
    db.refresh(anchor)
    out = AnchorOut.from_model(anchor, _pose_form(form))
    await manager.broadcast_anchor_event("anchor.updated", out.model_dump(mode="json"))
    return out


@router.delete("/{anchor_id}", status_code=204)
async def delete_anchor(anchor_id: str, db: Session = Depends(get_db)):
    anchor = db.get(Anchor, anchor_id)
    if anchor is None:
        raise HTTPException(status_code=404, detail="anchor not found")
    anchor_id_value = anchor.id
    db.delete(anchor)
    db.commit()
    await manager.broadcast_anchor_event("anchor.deleted", {"id": anchor_id_value})
