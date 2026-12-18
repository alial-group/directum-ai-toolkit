// Idiomatic C# (.NET 8) integration client for Alial API (https://api.alial.group).
// Can be wrapped inside a Directum RX isolated area / server function or external connector.
//
// OpenAPI: https://api.alial.group/docs
// Website: https://alial.group

using System;
using System.IO;
using System.Net.Http;
using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

namespace Alial.ApiClient;

public sealed class AlialDocumentClient : IDisposable
{
    private readonly HttpClient _http;
    private readonly bool _ownsClient;

    public AlialDocumentClient(string apiKey, string baseUrl = "https://api.alial.group", HttpClient? httpClient = null)
    {
        if (string.IsNullOrWhiteSpace(apiKey))
            throw new ArgumentException("API key (ak_live_...) is required.", nameof(apiKey));

        _ownsClient = httpClient is null;
        _http = httpClient ?? new HttpClient { Timeout = TimeSpan.FromSeconds(180) };
        _http.BaseAddress = new Uri(baseUrl.TrimEnd('/') + "/");
        _http.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", apiKey);
    }

    /// <summary>
    /// Recognizes a payment invoice via POST /v1/invoices (JSON base64 payload).
    /// Returns raw JSON document containing `result` fields and `needs_review` checks.
    /// </summary>
    public async Task<JsonDocument> RecognizeInvoiceAsync(
        byte[] fileBytes,
        string fileName,
        string? ourInns = null,
        bool asyncMode = false,
        CancellationToken ct = default)
    {
        var payload = new
        {
            file_name = fileName,
            file_base64 = Convert.ToBase64String(fileBytes),
            our_inns = ourInns,
            async = asyncMode,
        };

        using var content = new StringContent(
            JsonSerializer.Serialize(payload),
            Encoding.UTF8,
            "application/json");

        using var response = await _http.PostAsync("v1/invoices", content, ct).ConfigureAwait(false);
        var body = await response.Content.ReadAsStringAsync(ct).ConfigureAwait(false);

        if (!response.IsSuccessStatusCode)
            throw new HttpRequestException($"Alial API returned {(int)response.StatusCode}: {body}");

        return JsonDocument.Parse(body);
    }

    /// <summary>
    /// Compares two contract revisions via POST /v1/compare/process.
    /// </summary>
    public async Task<JsonDocument> CompareDocumentsAsync(
        Stream fileA,
        string fileAName,
        Stream fileB,
        string fileBName,
        CancellationToken ct = default)
    {
        using var form = new MultipartFormDataContent();
        form.Add(new StreamContent(fileA), "file_a", fileAName);
        form.Add(new StreamContent(fileB), "file_b", fileBName);

        using var response = await _http.PostAsync("v1/compare/process", form, ct).ConfigureAwait(false);
        var body = await response.Content.ReadAsStringAsync(ct).ConfigureAwait(false);

        if (!response.IsSuccessStatusCode)
            throw new HttpRequestException($"Alial API returned {(int)response.StatusCode}: {body}");

        return JsonDocument.Parse(body);
    }

    public void Dispose()
    {
        if (_ownsClient)
            _http.Dispose();
    }
}
