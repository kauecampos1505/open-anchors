// Open-Anchors Unity SDK — Anchor model.
// MIT License. Copyright (c) 2026 Kauê Cerqueira Martins Campos.
using System;
using System.Collections.Generic;

namespace OpenAnchors
{
    /// <summary>An anchor as returned by the Open-Anchors API.</summary>
    [Serializable]
    public class Anchor
    {
        public string id;
        public string name;
        public string description;
        public GeoPose geopose;
        public string content_type;
        public string content;
        public string content_url;
        public List<string> tags;
        public string visibility;
        public string created_by;
        public string created_at;
        public string updated_at;
    }

    /// <summary>Payload for creating an anchor (quaternion form).</summary>
    [Serializable]
    public class AnchorCreateRequest
    {
        public string name;
        public string description;
        public GeoPosePosition position;
        public GeoPoseQuaternion quaternion;
        public string content_type = "text";
        public string content = "";
        public string content_url = "";
        public List<string> tags = new List<string>();
        public string visibility = "public";
        public string created_by = "";
    }

    /// <summary>Payload for creating an anchor (Basic-YPR form).</summary>
    [Serializable]
    public class AnchorCreateYprRequest
    {
        public string name;
        public string description;
        public GeoPosePosition position;
        public GeoPoseAngles angles;
        public string content_type = "text";
        public string content = "";
        public string content_url = "";
        public List<string> tags = new List<string>();
        public string visibility = "public";
        public string created_by = "";
    }
}
