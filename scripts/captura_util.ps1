Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Win32Capture {
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr hWnd, int X, int Y, int nWidth, int nHeight, bool bRepaint);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr hWnd, IntPtr hWndInsertAfter, int X, int Y, int cx, int cy, uint uFlags);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr hwnd, int dwAttribute, out RECT pvAttribute, int cbAttribute);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hwnd, IntPtr hdcBlt, uint nFlags);
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
}
"@
[Win32Capture]::SetProcessDPIAware() | Out-Null

function Save-Screen {
    param([string]$Path)
    $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
    $bmp.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Output "CAPTURA $Path"
}

function Save-Window {
    param([IntPtr]$Hwnd, [string]$Path)
    $rect = New-Object Win32Capture+RECT
    # DWMWA_EXTENDED_FRAME_BOUNDS = 9: excluye sombras y bordes invisibles
    $dwm = [Win32Capture]::DwmGetWindowAttribute($Hwnd, 9, [ref]$rect, 16)
    if ($dwm -ne 0) { [Win32Capture]::GetWindowRect($Hwnd, [ref]$rect) | Out-Null }
    $w = $rect.Right - $rect.Left
    $h = $rect.Bottom - $rect.Top
    if ($w -le 0 -or $h -le 0) { throw "Ventana sin dimensiones" }
    $bmp = New-Object System.Drawing.Bitmap $w, $h
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($rect.Left, $rect.Top, 0, 0, (New-Object System.Drawing.Size $w, $h))
    $bmp.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Output "CAPTURA $Path ($w x $h)"
}

function Save-WindowPrint {
    param([IntPtr]$Hwnd, [string]$Path)
    $rect = New-Object Win32Capture+RECT
    [Win32Capture]::GetWindowRect($Hwnd, [ref]$rect) | Out-Null
    $w = $rect.Right - $rect.Left
    $h = $rect.Bottom - $rect.Top
    if ($w -le 0 -or $h -le 0) { throw "Ventana sin dimensiones" }
    $bmp = New-Object System.Drawing.Bitmap $w, $h
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $hdc = $g.GetHdc()
    # PW_RENDERFULLCONTENT = 2
    $ok = [Win32Capture]::PrintWindow($Hwnd, $hdc, 2)
    $g.ReleaseHdc($hdc)
    $g.Dispose()
    $bmp.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    Write-Output "CAPTURA_PRINT $Path ($w x $h) ok=$ok"
}

function Wait-Window {
    param([string]$Title, [int]$TimeoutSeconds = 20)
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        $p = Get-Process | Where-Object { $_.MainWindowTitle -eq $Title } | Select-Object -First 1
        if ($p -and $p.MainWindowHandle -ne 0) { return $p }
        Start-Sleep -Milliseconds 400
    }
    throw "No se encontro la ventana: $Title"
}

function Wait-WindowLike {
    param([string]$Pattern, [int]$TimeoutSeconds = 20)
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        $p = Get-Process | Where-Object { $_.MainWindowTitle -like $Pattern } | Select-Object -First 1
        if ($p -and $p.MainWindowHandle -ne 0) { return $p }
        Start-Sleep -Milliseconds 400
    }
    throw "No se encontro la ventana: $Pattern"
}

function Focus-Window {
    param([IntPtr]$Hwnd, [switch]$Maximize)
    if ($Maximize) { [Win32Capture]::ShowWindow($Hwnd, 3) | Out-Null }
    else { [Win32Capture]::ShowWindow($Hwnd, 9) | Out-Null }
    # HWND_TOPMOST = -1; SWP_NOSIZE=1, SWP_NOMOVE=2, SWP_SHOWWINDOW=64
    [Win32Capture]::SetWindowPos($Hwnd, [IntPtr](-1), 0, 0, 0, 0, 0x0043) | Out-Null
    [Win32Capture]::BringWindowToTop($Hwnd) | Out-Null
    [Win32Capture]::SetForegroundWindow($Hwnd) | Out-Null
    Start-Sleep -Milliseconds 900
}
