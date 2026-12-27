using System.ComponentModel;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Net.Http;
using System.Reflection;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Input;
using Mafia.Core;

namespace Mafia.Launcher;

public partial class MainWindow : Window
{
    private const string Repository = "dbogak/Mafia";

    private enum GameState { NotStarted, Running, BrowserFailed, StartFailed }

    private static readonly string WebDirectory = Path.Combine(AppContext.BaseDirectory, "web");
    private static readonly Version CurrentVersion = Assembly.GetExecutingAssembly().GetName().Version!;

    private readonly HttpClient _http = new();
    private readonly LanguageCatalog _languages = LanguageCatalog.Load(Path.Combine(WebDirectory, "i18n"));
    private Language _language;
    private Task _updateCheck = Task.CompletedTask;
    private UpdateResult? _update; // null while the check is running
    private GameServer? _server;
    private GameState _game;

    public MainWindow()
    {
        InitializeComponent();
        _language = _languages.Pick(Settings.Load().Language, CultureInfo.CurrentUICulture);
        LanguageList.ItemsSource = _languages.All;
        LanguageList.SelectedItem = _language;
        ShowTexts();
        Loaded += (_, _) =>
        {
            PlayButton.Focus();
            _updateCheck = CheckForUpdatesAsync();
        };
    }

    public void BringToFront()
    {
        if (WindowState == WindowState.Minimized) WindowState = WindowState.Normal;
        Activate();
    }

    private async Task CheckForUpdatesAsync()
    {
        _update = null;
        ShowTexts();
        _update = await new UpdateChecker(_http, Repository, new Version(CurrentVersion.ToString(3))).CheckAsync();
        ShowTexts();
    }

    private async void OnPlay(object sender, RoutedEventArgs e)
    {
        PlayButton.IsEnabled = false;
        try
        {
            await _updateCheck; // never longer than UpdateChecker.Timeout
            _server ??= await GameServer.StartAsync(WebDirectory, CurrentVersion);
            _game = OpenInBrowser(_server.StartPage(_language.Code)) ? GameState.Running : GameState.BrowserFailed;
        }
        catch (Exception error) when (error is IOException or InvalidOperationException or System.Net.Sockets.SocketException)
        {
            _game = GameState.StartFailed;
        }
        finally
        {
            PlayButton.IsEnabled = true;
            ShowTexts();
        }
    }

    private void OnUpdateAction(object sender, RoutedEventArgs e)
    {
        if (_update is { State: UpdateState.Available, Page: { } page }) OpenInBrowser(page);
        else _updateCheck = CheckForUpdatesAsync();
    }

    private void OnLanguageChanged(object sender, SelectionChangedEventArgs e)
    {
        if (LanguageList.SelectedItem is not Language chosen || chosen == _language) return;
        _language = chosen;
        new Settings(chosen.Code).Save();
        ShowTexts();
    }

    private static bool OpenInBrowser(Uri address)
    {
        try
        {
            using var _ = Process.Start(new ProcessStartInfo(address.AbsoluteUri) { UseShellExecute = true });
            return true;
        }
        catch (Exception error) when (error is Win32Exception or InvalidOperationException)
        {
            return false;
        }
    }

    private void ShowTexts()
    {
        Panel.FlowDirection = _language.IsRightToLeft ? FlowDirection.RightToLeft : FlowDirection.LeftToRight;
        Title = TitleText.Text = _language["title"];
        ChooseText.Text = _language["launcher.chooseLanguage"];
        AutomationProperties.SetName(LanguageList, ChooseText.Text);
        PlayButton.Content = _language[_game == GameState.NotStarted ? "launcher.play" : "launcher.openAgain"];
        Label(MinimizeButton, "launcher.minimize");
        Label(CloseButton, "launcher.close");

        Spinner.Visibility = _update is null ? Visibility.Visible : Visibility.Collapsed;
        UpdateText.Text = _update?.State switch
        {
            null => _language["launcher.checking"],
            UpdateState.Available => _language.Format("launcher.updateAvailable", "version", _update.Version!.ToString(3)),
            UpdateState.UpToDate => _language.Format("launcher.upToDate", "version", CurrentVersion.ToString(3)),
            _ => _language["launcher.checkFailed"],
        };
        UpdateButton.Content = _language[_update?.State == UpdateState.Available ? "launcher.download" : "launcher.retry"];
        UpdateButton.Visibility = _update?.State is UpdateState.Available or UpdateState.Failed ? Visibility.Visible : Visibility.Collapsed;

        GameText.Text = _game switch
        {
            GameState.Running => _language["launcher.running"],
            GameState.BrowserFailed => _language.Format("launcher.browserFailed", "url", _server!.StartPage(_language.Code).ToString()),
            GameState.StartFailed => _language["launcher.startFailed"],
            _ => "",
        };
        GameText.Visibility = _game == GameState.NotStarted ? Visibility.Collapsed : Visibility.Visible;
    }

    private void Label(Button button, string key)
    {
        button.ToolTip = _language[key];
        AutomationProperties.SetName(button, _language[key]);
    }

    private void OnDrag(object sender, MouseButtonEventArgs e)
    {
        if (e.ButtonState == MouseButtonState.Pressed) DragMove();
    }

    private void OnMinimize(object sender, RoutedEventArgs e) => WindowState = WindowState.Minimized;

    private void OnClose(object sender, RoutedEventArgs e) => Close();
}
