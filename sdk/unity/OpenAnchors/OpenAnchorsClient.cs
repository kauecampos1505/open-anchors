// Open-Anchors Unity SDK — REST client for the Open-Anchors server.
// MIT License. Copyright (c) 2026 Kauê Cerqueira Martins Campos.
//
// Usage:
//   var client = gameObject.AddComponent<OpenAnchorsClient>();
//   client.serverUrl = "http://localhost:8000";
//   var anchors = await client.GetNearbyAnchorsAsync(lat, lon, radiusMeters);
//   var created = await client.CreateAnchorAsync(request);
//
// The client speaks the same REST API as the web dashboard. Anchor
// positions are OGC GeoPoses (WGS-84). See GeoPose.cs for the conversion
// to Unity world coordinates.
using System;
using System.Collections.Generic;
using System.Text;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Networking;

namespace OpenAnchors
{
    public class OpenAnchorsClient : MonoBehaviour
    {
        [Tooltip("Base URL of the Open-Anchors server, e.g. http://localhost:8000")]
        public string serverUrl = "http://localhost:8000";

        [Serializable]
        private class AnchorListWrapper
        {
            public List<Anchor> anchors;
        }

        private string Url(string path) => serverUrl.TrimEnd('/') + path;

        private static async Task<T> SendAsync<T>(UnityWebRequest request)
        {
            var operation = request.SendWebRequest();
            while (!operation.isDone) await Task.Yield();
            if (request.result != UnityWebRequest.Result.Success)
            {
                throw new InvalidOperationException(
                    $"Open-Anchors request failed ({request.responseCode}): {request.error} — {request.downloadHandler?.text}");
            }
            return JsonUtility.FromJson<T>(request.downloadHandler.text);
        }

        private static async Task<List<Anchor>> SendAnchorListAsync(UnityWebRequest request)
        {
            var operation = request.SendWebRequest();
            while (!operation.isDone) await Task.Yield();
            if (request.result != UnityWebRequest.Result.Success)
            {
                throw new InvalidOperationException(
                    $"Open-Anchors request failed ({request.responseCode}): {request.error} — {request.downloadHandler?.text}");
            }
            // The API returns a bare JSON array; wrap it for JsonUtility.
            var wrapped = JsonUtility.FromJson<AnchorListWrapper>(
                "{\"anchors\":" + request.downloadHandler.text + "}");
            return wrapped.anchors ?? new List<Anchor>();
        }

        /// <summary>List anchors (newest first).</summary>
        public Task<List<Anchor>> ListAnchorsAsync(int limit = 100)
        {
            var request = UnityWebRequest.Get(Url($"/api/v1/anchors?limit={limit}"));
            return SendAnchorListAsync(request);
        }

        /// <summary>Anchors within <paramref name="radiusMeters"/> of a point, nearest first.</summary>
        public Task<List<Anchor>> GetNearbyAnchorsAsync(double latitude, double longitude, double radiusMeters = 500)
        {
            var request = UnityWebRequest.Get(
                Url($"/api/v1/anchors/nearby?lat={latitude}&lon={longitude}&radius_m={radiusMeters}"));
            return SendAnchorListAsync(request);
        }

        /// <summary>Fetch a single anchor by id.</summary>
        public Task<Anchor> GetAnchorAsync(string anchorId)
        {
            var request = UnityWebRequest.Get(Url($"/api/v1/anchors/{Uri.EscapeDataString(anchorId)}"));
            return SendAsync<Anchor>(request);
        }

        /// <summary>Create an anchor (quaternion form).</summary>
        public Task<Anchor> CreateAnchorAsync(AnchorCreateRequest anchor)
        {
            var body = Encoding.UTF8.GetBytes(JsonUtility.ToJson(anchor));
            var request = new UnityWebRequest(Url("/api/v1/anchors"), "POST");
            request.uploadHandler = new UploadHandlerRaw(body);
            request.downloadHandler = new DownloadHandlerBuffer();
            request.SetRequestHeader("Content-Type", "application/json");
            return SendAsync<Anchor>(request);
        }

        /// <summary>Create an anchor (Basic-YPR form).</summary>
        public Task<Anchor> CreateAnchorAsync(AnchorCreateYprRequest anchor)
        {
            var body = Encoding.UTF8.GetBytes(JsonUtility.ToJson(anchor));
            var request = new UnityWebRequest(Url("/api/v1/anchors?form=ypr"), "POST");
            request.uploadHandler = new UploadHandlerRaw(body);
            request.downloadHandler = new DownloadHandlerBuffer();
            request.SetRequestHeader("Content-Type", "application/json");
            return SendAsync<Anchor>(request);
        }

        /// <summary>Delete an anchor by id.</summary>
        public async Task DeleteAnchorAsync(string anchorId)
        {
            var request = UnityWebRequest.Delete(Url($"/api/v1/anchors/{Uri.EscapeDataString(anchorId)}"));
            var operation = request.SendWebRequest();
            while (!operation.isDone) await Task.Yield();
            if (request.result != UnityWebRequest.Result.Success && request.responseCode != 204)
            {
                throw new InvalidOperationException(
                    $"Open-Anchors delete failed ({request.responseCode}): {request.error}");
            }
        }

        /// <summary>Upload a scan file (photos / point cloud) for a map.</summary>
        public async Task<string> UploadScanAsync(byte[] fileBytes, string fileName, string mapName = "default")
        {
            var form = new WWWForm();
            form.AddBinaryData("file", fileBytes, fileName);
            form.AddField("map_name", mapName);
            var request = UnityWebRequest.Post(Url("/api/v1/scans"), form);
            var operation = request.SendWebRequest();
            while (!operation.isDone) await Task.Yield();
            if (request.result != UnityWebRequest.Result.Success)
            {
                throw new InvalidOperationException(
                    $"Open-Anchors scan upload failed ({request.responseCode}): {request.error}");
            }
            return request.downloadHandler.text;
        }
    }
}
