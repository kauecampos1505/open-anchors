"""Visual localization endpoint (optional OpenVPS/HLOC backend)."""

from __future__ import annotations

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from ..hloc import LocalizationNotConfiguredError, localize_image
from ..schemas import LocalizeResponse

router = APIRouter(prefix="/api/v1", tags=["localize"])


@router.post("/localize", response_model=LocalizeResponse)
async def localize(
    image: UploadFile = File(..., description="Photo of the place."),
    map_name: str = Form("default"),
):
    """Localize a photo: return the camera GeoPose for the place shown.

    Requires a configured visual-localization backend
    (``OPENANCHORS_HLOC_ENDPOINT``). Without one, this endpoint returns
    HTTP 501 with an explanation — it never invents a pose.
    """
    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="empty image upload")
    try:
        return await localize_image(
            image_bytes,
            image.filename or "photo.jpg",
            image.content_type or "image/jpeg",
            map_name=map_name,
        )
    except LocalizationNotConfiguredError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
