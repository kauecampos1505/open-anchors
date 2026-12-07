"""Scan uploads: photos / point clouds used to build a VPS map.

Uploading a scan stores the file on disk and its metadata in the
database. Turning a scan into a localizable map requires the optional
OpenVPS/HLOC integration (see ``hloc.py``); until then a scan's status
stays ``uploaded`` and the API is honest about that.
"""

from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from .. import config
from ..database import get_db
from ..models import Scan
from ..schemas import ScanOut

router = APIRouter(prefix="/api/v1/scans", tags=["scans"])


@router.post("", response_model=ScanOut, status_code=201)
async def upload_scan(
    file: UploadFile = File(...),
    map_name: str = Form("default"),
    note: str = Form(""),
    db: Session = Depends(get_db),
):
    contents = await file.read()
    if len(contents) > config.MAX_SCAN_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"scan exceeds {config.MAX_SCAN_UPLOAD_BYTES} bytes",
        )
    if not contents:
        raise HTTPException(status_code=400, detail="empty scan upload")
    config.SCANS_DIR.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid.uuid4()}_{Path(file.filename or 'scan').name}"
    stored_path = config.SCANS_DIR / stored_name
    stored_path.write_bytes(contents)
    scan = Scan(
        filename=file.filename or "scan",
        stored_path=str(stored_path),
        size_bytes=len(contents),
        content_type=file.content_type or "",
        map_name=map_name,
        status="uploaded",
        note=note,
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    return scan


@router.get("", response_model=list[ScanOut])
def list_scans(
    map_name: str | None = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    query = db.query(Scan).order_by(Scan.created_at.desc())
    if map_name:
        query = query.filter(Scan.map_name == map_name)
    return query.offset(offset).limit(limit).all()


@router.get("/{scan_id}", response_model=ScanOut)
def get_scan(scan_id: str, db: Session = Depends(get_db)):
    scan = db.get(Scan, scan_id)
    if scan is None:
        raise HTTPException(status_code=404, detail="scan not found")
    return scan
