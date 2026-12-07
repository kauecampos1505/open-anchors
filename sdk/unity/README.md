# Open-Anchors Unity SDK

Minimal C# client for the Open-Anchors server, for Unity 2021.3+.

## Files

| File | What it is |
| --- | --- |
| `OpenAnchorsClient.cs` | REST client: list / nearby / get / create / delete anchors, upload scans |
| `Anchor.cs` | Anchor model + create-request payloads (quaternion and YPR forms) |
| `GeoPose.cs` | OGC GeoPose types + conversion to Unity world coordinates |

## Install

Copy the `OpenAnchors/` folder into your Unity project's `Assets/` directory.
No external packages are required (uses `UnityWebRequest` only).

## Quick start

```csharp
using OpenAnchors;
using UnityEngine;

public class AnchorDemo : MonoBehaviour
{
    async void Start()
    {
        var client = gameObject.AddComponent<OpenAnchorsClient>();
        client.serverUrl = "http://localhost:8000";

        // Anchors near Praça da Sé, São Paulo.
        var anchors = await client.GetNearbyAnchorsAsync(-23.5505, -46.6333, 500);
        foreach (var anchor in anchors)
            Debug.Log($"{anchor.name} — {anchor.geopose.position.lat}, {anchor.geopose.position.lon}");

        // Create an anchor (Basic-YPR form).
        var created = await client.CreateAnchorAsync(new AnchorCreateYprRequest
        {
            name = "Museum entrance",
            position = new GeoPosePosition { lat = -23.5505, lon = -46.6333, h = 760 },
            angles = new GeoPoseAngles { yaw = 90 },
            content_type = "text",
            content = "Welcome to the museum",
        });
        Debug.Log($"Created anchor {created.id}");
    }
}
```

## Placing anchors in the scene

`GeoPose.ToLocalPosition(pose, origin)` converts a GeoPose to a Unity
world position relative to a local origin GeoPose (flat-earth
approximation, accurate for areas up to a few hundred metres). Use your
device's current GeoPose (from ARCore/ARKit geospatial or GPS) as the
origin, then place a GameObject at the returned position.

## Live sync

Multi-user sync is available over WebSocket (`/ws/anchors`) on the
server — anchor created/updated/deleted events are broadcast to all
connected clients. A native WebSocket client for Unity is on the
roadmap; until then, poll `GetNearbyAnchorsAsync` on an interval.
