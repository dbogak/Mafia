using System.Windows;

namespace Mafia.Launcher;

public partial class App : Application
{
    private const string InstanceName = "Mafia.Launcher.SingleInstance";
    private Mutex? _instance;

    protected override void OnStartup(StartupEventArgs e)
    {
        base.OnStartup(e);

        var showRequest = new EventWaitHandle(false, EventResetMode.AutoReset, InstanceName + ".Show");
        _instance = new Mutex(true, InstanceName, out var isFirst);
        if (!isFirst)
        {
            showRequest.Set(); // the running window comes to the front instead of a second copy
            Shutdown();
            return;
        }

        var window = new MainWindow();
        MainWindow = window;
        window.Show();
        ThreadPool.RegisterWaitForSingleObject(showRequest, (_, _) => Dispatcher.BeginInvoke(window.BringToFront), null, Timeout.Infinite, false);
    }
}
