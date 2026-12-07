// Open-Anchors Unity SDK — OGC GeoPose types.
// MIT License. Copyright (c) 2026 Kauê Cerqueira Martins Campos.
using System;
using UnityEngine;

namespace OpenAnchors
{
    /// <summary>WGS-84 position: latitude/longitude in degrees, height in metres.</summary>
    [Serializable]
    public class GeoPosePosition
    {
        public double lat;
        public double lon;
        public double h;
    }

    /// <summary>Unit quaternion (x, y, z, w).</summary>
    [Serializable]
    public class GeoPoseQuaternion
    {
        public double x;
        public double y;
        public double z;
        public double w = 1.0;

        public Quaternion ToUnityQuaternion()
        {
            // OGC GeoPose uses a right-handed ENU frame; Unity uses left-handed Y-up.
            // This conversion maps ENU (x=east, y=north, z=up) to Unity (x=east, y=up, z=north).
            return new Quaternion((float)x, (float)z, (float)-y, (float)w);
        }
    }

    /// <summary>Yaw/pitch/roll in degrees (Basic-YPR form).</summary>
    [Serializable]
    public class GeoPoseAngles
    {
        public double yaw;
        public double pitch;
        public double roll;
    }

    /// <summary>An OGC GeoPose (position + orientation, quaternion form).</summary>
    [Serializable]
    public class GeoPose
    {
        public GeoPosePosition position = new GeoPosePosition();
        public GeoPoseQuaternion quaternion = new GeoPoseQuaternion();

        /// <summary>Approximate conversion of a GeoPose to a Unity world position
        /// relative to a local origin GeoPose (flat-earth approximation, good
        /// for areas up to a few hundred metres).</summary>
        public static Vector3 ToLocalPosition(GeoPose pose, GeoPose origin)
        {
            const double earthRadius = 6371008.8;
            double dLat = Mathf.Deg2Rad * (float)(pose.position.lat - origin.position.lat);
            double dLon = Mathf.Deg2Rad * (float)(pose.position.lon - origin.position.lon);
            double latRad = Mathf.Deg2Rad * (float)origin.position.lat;
            float east = (float)(dLon * earthRadius * Math.Cos(latRad));
            float north = (float)(dLat * earthRadius);
            float up = (float)(pose.position.h - origin.position.h);
            return new Vector3(east, up, north);
        }
    }
}
