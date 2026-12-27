using System.Globalization;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Text.RegularExpressions;
using Mafia.Core;

const string Repository = "owner/game";
var web = Path.Combine(AppContext.BaseDirectory, "web");
var current = new Version(1, 2, 3);
var failures = 0;

// Languages
var languages = LanguageCatalog.Load(Path.Combine(web, "i18n"));
var russian = languages.Find("ru")!;
foreach (var language in languages.All)
{
    Check($"{language.Code}: same texts as Russian", language.Keys.Order().SequenceEqual(russian.Keys.Order()));
    Check($"{language.Code}: no empty texts", language.Keys.All(key => language[key].Trim() != ""));
    Check($"{language.Code}: same placeholders as Russian", russian.Keys.All(key => Placeholders(language[key]).SequenceEqual(Placeholders(russian[key]))));
    Check($"{language.Code}: direction", language["dir"] == (language.Code == "fa" ? "rtl" : "ltr"));
}
Check("every language file is offered", Directory.GetFiles(Path.Combine(web, "i18n")).Length == LanguageCatalog.Codes.Length);
Check("saved language wins", languages.Pick("ko", new CultureInfo("ru-RU")).Code == "ko");
Check("system language is next", languages.Pick(null, new CultureInfo("ru-RU")).Code == "ru");
Check("unknown languages fall back to English", languages.Pick("xx", new CultureInfo("pt-BR")).Code == "en");

// Update check
Check("version with v", UpdateChecker.ParseVersion("v1.2.3") == current);
Check("version with two parts", UpdateChecker.ParseVersion("1.2") == new Version(1, 2, 0));
Check("not a version", UpdateChecker.ParseVersion("latest") is null && UpdateChecker.ParseVersion(null) is null);

var newer = await CheckUpdate(HttpStatusCode.OK, Release("v1.3.0"));
Check("newer release is offered", newer is { State: UpdateState.Available } && newer.Version == new Version(1, 3, 0) && newer.Page!.AbsolutePath.EndsWith("v1.3.0"));
Check("same release", (await CheckUpdate(HttpStatusCode.OK, Release("v1.2.3"))).State == UpdateState.UpToDate);
Check("older release", (await CheckUpdate(HttpStatusCode.OK, Release("v1.2.2"))).State == UpdateState.UpToDate);
Check("no releases yet", (await CheckUpdate(HttpStatusCode.NotFound, "{}")).State == UpdateState.UpToDate);
Check("server error", (await CheckUpdate(HttpStatusCode.InternalServerError, "")).State == UpdateState.Failed);
Check("answer is not JSON", (await CheckUpdate(HttpStatusCode.OK, "<html>")).State == UpdateState.Failed);
Check("answer without a version", (await CheckUpdate(HttpStatusCode.OK, "{}")).State == UpdateState.Failed);
Check("foreign download page is refused", (await CheckUpdate(HttpStatusCode.OK, Release("v9.0.0", "https://example.com/"))).State == UpdateState.Failed);
Check("no network", (await new UpdateChecker(new HttpClient(new FakeSite(() => throw new HttpRequestException())), Repository, current).CheckAsync()).State == UpdateState.Failed);

// Server
using var http = new HttpClient();
await using (var server = await GameServer.StartAsync(web, current, 0))
{
    Check("listens on this computer only", server.Address.Host == "127.0.0.1");
    Check("start page carries the language", server.StartPage("fa").Query == "?lang=fa");

    var page = await http.GetAsync(server.StartPage("ru"));
    var html = await page.Content.ReadAsStringAsync();
    Check("start page opens", page.StatusCode == HttpStatusCode.OK && page.Content.Headers.ContentType!.MediaType == "text/html");
    Check("start page has a content policy", page.Headers.Contains("Content-Security-Policy"));

    var links = Regex.Matches(html, "(?:src|href)=\"([^\"]+)\"").Select(match => match.Groups[1].Value).ToArray();
    Check("start page has links", links.Length > 5);
    foreach (var link in links)
        Check($"file exists: {link}", (await http.GetAsync(new Uri(server.Address, link))).IsSuccessStatusCode);

    Check("version is reported", await http.GetStringAsync(new Uri(server.Address, "/api/app")) == """{"version":"1.2.3"}""");
    Check("missing file", (await http.GetAsync(new Uri(server.Address, "/nothing"))).StatusCode == HttpStatusCode.NotFound);
    Check("files outside the web folder stay closed", !(await http.GetAsync(new Uri(server.Address, "/..%2fMafia.Core.dll"))).IsSuccessStatusCode);

    var foreign = new HttpRequestMessage(HttpMethod.Get, server.Address) { Headers = { Host = "evil.example" } };
    Check("foreign host name is refused", (await http.SendAsync(foreign)).StatusCode == HttpStatusCode.BadRequest);
}

using (var busy = new TcpListener(IPAddress.Loopback, 0))
{
    busy.Start();
    var port = ((IPEndPoint)busy.LocalEndpoint).Port;
    await using var server = await GameServer.StartAsync(web, current, port);
    Check("busy port: another one is used", server.Address.Port != port && (await http.GetAsync(server.Address)).IsSuccessStatusCode);
}

Console.WriteLine(failures == 0 ? "All checks passed." : $"Failed checks: {failures}");
return failures == 0 ? 0 : 1;

void Check(string name, bool passed)
{
    if (!passed) failures++;
    Console.WriteLine($"{(passed ? "ok  " : "FAIL")} {name}");
}

static IEnumerable<string> Placeholders(string text) => Regex.Matches(text, @"\{\w+\}").Select(match => match.Value).Order();

static string Release(string tag, string site = $"https://github.com/{Repository}/releases/tag/") =>
    $$"""{"tag_name":"{{tag}}","html_url":"{{site}}{{tag}}"}""";

Task<UpdateResult> CheckUpdate(HttpStatusCode status, string body) =>
    new UpdateChecker(new HttpClient(new FakeSite(() => new HttpResponseMessage(status) { Content = new StringContent(body, Encoding.UTF8) })), Repository, current).CheckAsync();

/// <summary>Answers instead of GitHub, so the checks need no network.</summary>
sealed class FakeSite(Func<HttpResponseMessage> answer) : HttpMessageHandler
{
    protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken) => Task.FromResult(answer());
}
