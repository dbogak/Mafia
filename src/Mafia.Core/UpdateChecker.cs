using System.Net;
using System.Net.Http.Headers;
using System.Text.Json;

namespace Mafia.Core;

public enum UpdateState { UpToDate, Available, Failed }

public sealed record UpdateResult(UpdateState State, Version? Version = null, Uri? Page = null);

/// <summary>Compares the running version with the latest GitHub release. Nothing about the player is sent.</summary>
public sealed class UpdateChecker(HttpClient http, string repository, Version current)
{
    public static readonly TimeSpan Timeout = TimeSpan.FromSeconds(6);

    public async Task<UpdateResult> CheckAsync(CancellationToken cancellation = default)
    {
        using var limit = CancellationTokenSource.CreateLinkedTokenSource(cancellation);
        limit.CancelAfter(Timeout);
        try
        {
            using var request = new HttpRequestMessage(HttpMethod.Get, $"https://api.github.com/repos/{repository}/releases/latest");
            request.Headers.UserAgent.Add(new ProductInfoHeaderValue("MafiaLauncher", current.ToString(3)));
            request.Headers.Accept.ParseAdd("application/vnd.github+json");

            using var response = await http.SendAsync(request, limit.Token);
            if (response.StatusCode == HttpStatusCode.NotFound) return new(UpdateState.UpToDate); // no releases yet
            response.EnsureSuccessStatusCode();

            using var release = JsonDocument.Parse(await response.Content.ReadAsStringAsync(limit.Token));
            var latest = ParseVersion(release.RootElement.GetProperty("tag_name").GetString());
            if (latest is null) return new(UpdateState.Failed);
            if (latest <= current) return new(UpdateState.UpToDate);

            // The page is opened in the player's browser, so only this repository's own pages are accepted.
            var page = release.RootElement.GetProperty("html_url").GetString();
            return page is not null && page.StartsWith($"https://github.com/{repository}/releases/", StringComparison.OrdinalIgnoreCase)
                ? new(UpdateState.Available, latest, new Uri(page))
                : new(UpdateState.Failed);
        }
        catch (OperationCanceledException) when (!cancellation.IsCancellationRequested)
        {
            return new(UpdateState.Failed);
        }
        catch (Exception error) when (error is HttpRequestException or JsonException or KeyNotFoundException or InvalidOperationException)
        {
            return new(UpdateState.Failed);
        }
    }

    /// <summary>Accepts "v1.2.3", "1.2.3" and "1.2"; always returns three parts so versions compare correctly.</summary>
    public static Version? ParseVersion(string? tag) =>
        Version.TryParse(tag?.Trim().TrimStart('v', 'V'), out var version)
            ? new Version(version.Major, version.Minor, Math.Max(version.Build, 0))
            : null;
}
