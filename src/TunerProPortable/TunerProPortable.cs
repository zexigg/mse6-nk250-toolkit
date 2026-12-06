using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Collections.Generic;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using System.Threading;

internal static class PortableLauncher
{
    // Quote every argument using the Windows CommandLineToArgvW rules.
    private static string Quote(string value)
    {
        var result = new StringBuilder("\"");
        int slashes = 0;
        foreach (char ch in value)
        {
            if (ch == '\\') { ++slashes; continue; }
            if (ch == '"') result.Append('\\', slashes * 2 + 1);
            else result.Append('\\', slashes);
            slashes = 0;
            result.Append(ch);
        }
        return result.Append('\\', slashes * 2).Append('"').ToString();
    }

    private static object Rebase(object value, string previous, string current)
    {
        var text = value as string;
        if (text != null)
        {
            if (!String.IsNullOrEmpty(previous) &&
                (text.Equals(previous, StringComparison.OrdinalIgnoreCase) ||
                 text.StartsWith(previous + "\\", StringComparison.OrdinalIgnoreCase)))
                return current + text.Substring(previous.Length);
            return text;
        }
        var map = value as Dictionary<string, object>;
        if (map != null)
            foreach (var key in new List<string>(map.Keys)) map[key] = Rebase(map[key], previous, current);
        var list = value as object[];
        if (list != null)
            for (int i = 0; i < list.Length; ++i) list[i] = Rebase(list[i], previous, current);
        var array = value as System.Collections.ArrayList;
        if (array != null)
            for (int i = 0; i < array.Count; ++i) array[i] = Rebase(array[i], previous, current);
        return value;
    }

    [STAThread]
    private static int Main(string[] args)
    {
        string root = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
        string app = Path.Combine(root, "App", "TunerPro.exe");
        string data = Path.Combine(root, "Data");
        bool probe = Array.Exists(args, a => a.Equals("-exitafterload", StringComparison.OrdinalIgnoreCase));
        // One launcher per package prevents concurrent settings writes, also across users.
        string lockId = "Local\\TunerProPortable_" + root.ToUpperInvariant().GetHashCode().ToString("X8");
        using (var mutex = new Mutex(false, lockId))
        {
            bool acquired;
            try { acquired = mutex.WaitOne(0); }
            catch (AbandonedMutexException) { acquired = true; }
            if (!acquired) return 2;
            try
            {
                if (!File.Exists(app)) throw new FileNotFoundException("Missing App\\TunerPro.exe. Extract the entire ZIP first.", app);
                Directory.CreateDirectory(data);
                Directory.CreateDirectory(Path.Combine(data, "Plugins"));
                string settingsPath = Path.Combine(data, "TunerProSettingsFree.json");
                string marker = Path.Combine(data, ".portable-root.txt");
                string previous = File.Exists(marker) ? File.ReadAllText(marker, Encoding.UTF8).Trim() : "";
                if (File.Exists(settingsPath) && previous != root)
                {
                    var serializer = new JavaScriptSerializer();
                    serializer.MaxJsonLength = 16 * 1024 * 1024;
                    var settings = serializer.DeserializeObject(File.ReadAllText(settingsPath, Encoding.UTF8));
                    string updated = serializer.Serialize(Rebase(settings, previous, root));
                    string temp = settingsPath + ".portable-tmp";
                    File.WriteAllText(temp, updated, new UTF8Encoding(false));
                    File.Replace(temp, settingsPath, null);
                }
                File.WriteAllText(marker, root, new UTF8Encoding(false));
                var arguments = new List<string>();
                // Native v6 isolation: both settings and plug-ins travel with the package.
                arguments.Add("-settingsdir"); arguments.Add(data);
                arguments.Add("-plugindir"); arguments.Add(Path.Combine(data, "Plugins"));
                arguments.Add("-newinstance");
                arguments.AddRange(args);
                var command = new StringBuilder();
                foreach (string arg in arguments) { if (command.Length > 0) command.Append(' '); command.Append(Quote(arg)); }
                var start = new ProcessStartInfo(app, command.ToString());
                start.WorkingDirectory = Path.Combine(root, "App");
                start.UseShellExecute = false;
                using (var child = Process.Start(start))
                {
                    child.WaitForExit();
                    return child.ExitCode;
                }
            }
            catch (Exception error)
            {
                try { File.WriteAllText(Path.Combine(root, "launcher-error.txt"), error.ToString(), new UTF8Encoding(false)); } catch { }
                if (!probe) MessageBox.Show(error.Message, "TunerPro Portable", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return 1;
            }
            finally { mutex.ReleaseMutex(); }
        }
    }
}
