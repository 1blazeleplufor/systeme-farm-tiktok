# Auto-import TikTok (Noë) : pendant 15 min, ce script répond tout seul aux fenêtres Windows de Chrome.
#  - fenêtre « Enregistrer sous »  -> Entrée (garde le nom proposé)
#  - fenêtre « Ouvrir »            -> tape le chemin de la vidéo suivante (tiktok_1, puis tiktok_2, puis tiktok_3) et Entrée
# Il ne clique nulle part ailleurs, n'envoie rien sur Internet, et s'arrête tout seul.
Add-Type -AssemblyName System.Windows.Forms
$shell = New-Object -ComObject WScript.Shell
$dossiers = @("$env:USERPROFILE\Downloads", "$env:USERPROFILE\Desktop", "$env:USERPROFILE\Videos", "$env:USERPROFILE\Documents", "$env:USERPROFILE\OneDrive\Bureau", "$env:USERPROFILE\OneDrive\Desktop")
function Trouve($n) {
  $f = Get-ChildItem -Path $dossiers -Filter "tiktok_$n*.mp4" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
  if ($f) { return $f.FullName } else { return $null }
}
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class W {
  public delegate bool EnumProc(IntPtr h, IntPtr p);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr p);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  public static IntPtr Find(string t) { IntPtr r = IntPtr.Zero;
    EnumWindows((h, p) => { if (!IsWindowVisible(h)) return true; var s = new StringBuilder(256); GetWindowText(h, s, 256);
      if (s.ToString() == t) { r = h; return false; } return true; }, IntPtr.Zero); return r; }
}
"@
$suivant = 1
$fin = (Get-Date).AddMinutes(15)
Write-Host "Auto-import TikTok lance. Laisse cette fenetre ouverte (elle se ferme seule)."
while ((Get-Date) -lt $fin -and $suivant -le 3) {
  foreach ($titre in @("Enregistrer sous", "Save As")) {
    $h = [W]::Find($titre)
    if ($h -ne [IntPtr]::Zero) { [W]::SetForegroundWindow($h) | Out-Null; Start-Sleep -Milliseconds 400; $shell.SendKeys("~"); Write-Host "Telechargement enregistre"; Start-Sleep 2 }
  }
  foreach ($titre in @("Ouvrir", "Open")) {
    $h = [W]::Find($titre)
    if ($h -ne [IntPtr]::Zero) {
      $chemin = Trouve $suivant
      if ($chemin) {
        [W]::SetForegroundWindow($h) | Out-Null; Start-Sleep -Milliseconds 500
        [System.Windows.Forms.Clipboard]::SetText($chemin)
        $shell.SendKeys("%n"); Start-Sleep -Milliseconds 300; $shell.SendKeys("^a"); $shell.SendKeys("^v"); Start-Sleep -Milliseconds 300; $shell.SendKeys("~")
        Write-Host "Video $suivant choisie : $chemin"; $suivant++; Start-Sleep 3
      }
    }
  }
  Start-Sleep -Milliseconds 700
}
Write-Host "Termine."; Start-Sleep 3
