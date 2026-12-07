"""Optional visual-localization backend (OpenVPS / HLOC).

Open-Anchors is deliberately usable WITHOUT any visual-localization
engine: anchors are GeoPoses, and the CRUD + proximity + multi-user sync
APIs work fully on their own. Visual localization ("take a photo, get a
GeoPose") is an optional integration:

* If ``OPENANCHORS_HLOC_ENDPOINT`` is set, ``/api/v1/localize`` forwards
  the uploaded image to that endpoint (expected to be an OpenVPS/HLOC
  service exposing ``POST /localize`` returning an OGC GeoPose) and
  returns its result.
* If it is not set, ``/api/v1/localize`` returns HTTP 501 with an honest
  explanation instead of pretending to localize.

This keeps the core honest and deployable, while giving teams that run
OpenVPS/HLOC a clean seam to plug visual localization in. See
``docs/ARCHITECTURE.md`` for the integration contract.
"""

from __future__ import annotations

import httpx

from . import config
from .schemas import LocalizeResponse


class LocalizationNotConfiguredError(RuntimeError):
    """Raised when no visual-localization backend is configured."""


async def localize_image(
    image_bytes: bytes,
    filename: str,
    content_type: str,
    map_name: str = "default",
) -> LocalizeResponse:
    """Localize an image via the configured HLOC/OpenVPS backend.

    Returns a ``LocalizeResponse``. Raises
    ``LocalizationNotConfiguredError`` when no backend is configured.
    """
    if not config.HLOC_ENDPOINT:
        raise LocalizationNotConfiguredError(
            "Visual localization is not configured: set "
            "OPENANCHORS_HLOC_ENDPOINT to an OpenVPS/HLOC service URL. "
            "Anchor CRUD, proximity search and multi-user sync work "
            "without it."
        )
    try:
        async with httpx.AsyncClient(timeout=config.HLOC_TIMEOUT_SECONDS) as client:
            response = await client.post(
                f"{config.HLOC_ENDPOINT.rstrip('/')}/localize",
                files={
                    "image": (filename, image_bytes, content_type),
                },
                data={"map_name": map_name},
            )
    except httpx.HTTPError as exc:
        return LocalizeResponse(
            status="failed",
            detail=f"Localization backend unreachable: {exc}",
        )
    if response.status_code != 200:
        return LocalizeResponse(
            status="failed",
            detail=(
                f"Localization backend returned HTTP "
                f"{response.status_code}: {response.text[:500]}"
            ),
        )
    payload = response.json()
    return LocalizeResponse(
        status="localized",
        geopose=payload.get("geopose"),
        confidence=payload.get("confidence"),
        map_name=payload.get("map_name", map_name),
        detail=payload.get("detail", ""),
    )
