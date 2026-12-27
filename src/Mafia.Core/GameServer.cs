using System.Net;
using System.Net.Sockets;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.FileProviders;
using Microsoft.Extensions.Logging;

namespace Mafia.Core;

/// <summary>Serves the browser game. Listens on this computer only.</summary>
public sealed class GameServer : IAsyncDisposable
{
    /// <summary>A fixed port keeps the browser's saved settings between launches; if it is taken, the system picks a free one.</summary>
    public const int PreferredPort = 47321;

    private readonly WebApplication _app;

    private GameServer(WebApplication app)
    {
        _app = app;
        Address = new Uri(app.Urls.First());
    }

    public Uri Address { get; }

    public Uri StartPage(string language) => new(Address, "/?lang=" + Uri.EscapeDataString(language));

    public static async Task<GameServer> StartAsync(string webDirectory, Version version, int port = PreferredPort)
    {
        try
        {
            return await StartOnPortAsync(webDirectory, version, port);
        }
        catch (Exception error) when (port != 0 && error is (IOException or SocketException))
        {
            // Taken by another program, or reserved by Windows (then it is a SocketException).
            return await StartOnPortAsync(webDirectory, version, 0);
        }
    }

    private static async Task<GameServer> StartOnPortAsync(string webDirectory, Version version, int port)
    {
        var builder = WebApplication.CreateSlimBuilder(new WebApplicationOptions { ContentRootPath = webDirectory });
        builder.Logging.ClearProviders();
        builder.WebHost.ConfigureKestrel(options =>
        {
            options.AddServerHeader = false;
            options.Listen(IPAddress.Loopback, port);
        });

        var app = builder.Build();
        app.Use(async (context, next) =>
        {
            // Other sites must not reach the game through a domain that points to 127.0.0.1.
            if (context.Request.Host.Host is not ("127.0.0.1" or "localhost"))
            {
                context.Response.StatusCode = StatusCodes.Status400BadRequest;
                return;
            }
            var headers = context.Response.Headers;
            headers.ContentSecurityPolicy = "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'";
            headers.XContentTypeOptions = "nosniff";
            headers["Referrer-Policy"] = "no-referrer";
            headers.CacheControl = "no-cache";
            await next();
        });

        var files = new PhysicalFileProvider(webDirectory);
        app.UseDefaultFiles(new DefaultFilesOptions { FileProvider = files });
        app.UseStaticFiles(new StaticFileOptions { FileProvider = files });
        app.MapGet("/api/app", () => Results.Text($$"""{"version":"{{version.ToString(3)}}"}""", "application/json"));

        try
        {
            await app.StartAsync();
        }
        catch
        {
            await app.DisposeAsync();
            throw;
        }
        return new GameServer(app);
    }

    public async ValueTask DisposeAsync()
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(2));
        await _app.StopAsync(limit.Token);
        await _app.DisposeAsync();
    }
}
