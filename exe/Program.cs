// Tarjeta de Servicio para Windows: muestra el mismo HTML del editor en una ventana propia.
using System.Diagnostics;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

static class Program
{
    [STAThread]
    static void Main()
    {
        using var uno = new Mutex(true, "Canopolis.EditorTarjetas", out bool primero);
        if (!primero) return;
        ApplicationConfiguration.Initialize();
        Application.Run(new Ventana());
    }
}

class Ventana : Form
{
    const string Sitio = "https://editor-tarjetas.example/";
    readonly WebView2 web = new() { Dock = DockStyle.Fill };
    // La carpeta conserva el nombre anterior para no perder la llave ni el ultimo trabajo
    readonly string carpeta = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Editor-Tarjetas");
    string ArchivoLlave => Path.Combine(carpeta, "llave.dat");
    bool guardado;

    public Ventana()
    {
        Text = "Tarjeta de Servicio";
        Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        var area = Screen.PrimaryScreen!.WorkingArea;
        Size = new Size(Math.Min(1200, area.Width), Math.Min(940, area.Height));
        StartPosition = FormStartPosition.CenterScreen;
        BackColor = Color.White;
        Controls.Add(web);
        Load += async (_, _) => await Abrir();
        FormClosing += Cerrar;
    }

    async Task Abrir()
    {
        try
        {
            Directory.CreateDirectory(carpeta);
            var env = await CoreWebView2Environment.CreateAsync(null, Path.Combine(carpeta, "datos"), new CoreWebView2EnvironmentOptions("--remote-debugging-port=9222 --remote-allow-origins=*"));
            await web.EnsureCoreWebView2Async(env);
        }
        catch (WebView2RuntimeNotFoundException)
        {
            MessageBox.Show(this, "Falta Microsoft Edge WebView2 en esta PC. Se abrirá la página de Microsoft para instalarlo; luego abre otra vez este programa.", Text);
            Process.Start(new ProcessStartInfo("https://developer.microsoft.com/microsoft-edge/webview2/") { UseShellExecute = true });
            Close(); return;
        }
        var c = web.CoreWebView2;
        c.Settings.AreDevToolsEnabled = false;
        c.Settings.IsStatusBarEnabled = false;
        c.Profile.PreferredColorScheme = CoreWebView2PreferredColorScheme.Light;

        c.AddWebResourceRequestedFilter(Sitio + "*", CoreWebView2WebResourceContext.All);
        c.WebResourceRequested += (_, e) =>
        {
            e.Response = e.Request.Uri == Sitio
                ? c.Environment.CreateWebResourceResponse(typeof(Ventana).Assembly.GetManifestResourceStream("editor.html"), 200, "OK", "Content-Type: text/html; charset=utf-8")
                : c.Environment.CreateWebResourceResponse(null, 404, "Not Found", "");
        };
        c.NavigationStarting += (_, e) => { if (e.Uri != Sitio && !e.Uri.StartsWith("data:image/png")) e.Cancel = true; };
        c.NewWindowRequested += (_, e) =>
        {
            e.Handled = true;
            if (e.Uri.StartsWith("https://")) Process.Start(new ProcessStartInfo(e.Uri) { UseShellExecute = true });
        };
        c.WebMessageReceived += (_, e) =>
        {
            if (e.Source != Sitio) return;
            using var j = JsonDocument.Parse(e.WebMessageAsJson);
            if (j.RootElement.TryGetProperty("key", out var k)) GuardarLlave(k.GetString() ?? "");
            if (j.RootElement.TryGetProperty("png", out var p) && j.RootElement.TryGetProperty("name", out var n))
            {
                string png = p.GetString() ?? "", nombre = n.GetString() ?? "";
                BeginInvoke(() => GuardarPng(png, nombre));
            }
        };
        await c.AddScriptToExecuteOnDocumentCreatedAsync(
            $"if (location.href === {JsonSerializer.Serialize(Sitio)}) window.__editorExe = {{ key: {JsonSerializer.Serialize(LeerLlave())} }};");
        c.Navigate(Sitio);
    }

    // Pregunta la carpeta y el nombre; Windows recuerda la ultima carpeta usada
    void GuardarPng(string png, string nombre)
    {
        object r;
        try
        {
            using var d = new SaveFileDialog { Title = "Save card as", FileName = nombre, Filter = "PNG (*.png)|*.png", DefaultExt = "png", AddExtension = true, OverwritePrompt = true };
            if (d.ShowDialog(this) == DialogResult.OK)
            {
                File.WriteAllBytes(d.FileName, Convert.FromBase64String(png));
                r = new { saved = true };
            }
            else r = new { saved = false };
        }
        catch (Exception e) { r = new { saved = false, error = e.Message }; }
        web.CoreWebView2?.PostWebMessageAsJson(JsonSerializer.Serialize(r));
    }

    // La llave queda cifrada por Windows para este usuario: copiada a otra PC no sirve.
    void GuardarLlave(string k)
    {
        try { File.WriteAllBytes(ArchivoLlave, ProtectedData.Protect(Encoding.UTF8.GetBytes(k), null, DataProtectionScope.CurrentUser)); }
        catch (Exception e) { MessageBox.Show(this, "No se pudo guardar la llave: " + e.Message, Text); }
    }

    string LeerLlave()
    {
        try { return Encoding.UTF8.GetString(ProtectedData.Unprotect(File.ReadAllBytes(ArchivoLlave), null, DataProtectionScope.CurrentUser)); }
        catch { return ""; }
    }

    // Guarda el último trabajo antes de cerrar
    async void Cerrar(object? s, FormClosingEventArgs e)
    {
        if (guardado || web.CoreWebView2 == null) return;
        e.Cancel = true; guardado = true;
        try { await Task.WhenAny(web.CoreWebView2.ExecuteScriptAsync("saveLastWork()"), Task.Delay(3000)); } catch { }
        Close();
    }
}
