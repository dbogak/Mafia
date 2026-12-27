using System.Globalization;
using System.Text.Json;

namespace Mafia.Core;

/// <summary>One interface language, loaded from web/i18n/{code}.json. The launcher and the browser game share these files.</summary>
public sealed class Language
{
    private readonly IReadOnlyDictionary<string, string> _texts;

    internal Language(string code, IReadOnlyDictionary<string, string> texts)
    {
        Code = code;
        _texts = texts;
    }

    public string Code { get; }
    public string Name => this["name"];
    public bool IsRightToLeft => this["dir"] == "rtl";
    public IEnumerable<string> Keys => _texts.Keys;

    public string this[string key] => _texts.TryGetValue(key, out var text) ? text : key;

    public string Format(string key, string placeholder, string value) => this[key].Replace("{" + placeholder + "}", value);
}

public sealed class LanguageCatalog
{
    /// <summary>Order in which the languages are offered.</summary>
    public static readonly string[] Codes = ["ru", "en", "zh", "ko", "ja", "id", "fa", "es", "fr", "de"];

    private LanguageCatalog(IReadOnlyList<Language> all) => All = all;

    public IReadOnlyList<Language> All { get; }

    public static LanguageCatalog Load(string directory) =>
        new([.. Codes.Select(code =>
        {
            using var document = JsonDocument.Parse(File.ReadAllText(Path.Combine(directory, code + ".json")));
            var texts = new Dictionary<string, string>();
            Flatten(document.RootElement, "", texts);
            return new Language(code, texts);
        })]);

    public Language? Find(string? code) => All.FirstOrDefault(language => language.Code == code);

    /// <summary>The saved choice, otherwise the system language, otherwise English.</summary>
    public Language Pick(string? saved, CultureInfo system) =>
        Find(saved) ?? Find(system.TwoLetterISOLanguageName) ?? Find("en")!;

    private static void Flatten(JsonElement element, string prefix, Dictionary<string, string> into)
    {
        foreach (var property in element.EnumerateObject())
        {
            var key = prefix + property.Name;
            if (property.Value.ValueKind == JsonValueKind.Object) Flatten(property.Value, key + ".", into);
            else into[key] = property.Value.GetString() ?? "";
        }
    }
}
