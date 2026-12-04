$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$results = Join-Path $root "results"
$screenshots = Join-Path $root "screenshots"
$work = Join-Path $root "work\hashmyfiles"
$archive = Join-Path $root "data\CPS6004_Assessment1_St Marys_Dataset.zip"
$toolZip = Join-Path $env:TEMP "HashMyFiles-x64.zip"
$toolDir = Join-Path $env:TEMP "HashMyFiles-x64"
$toolExe = Join-Path $toolDir "HashMyFiles.exe"
$csvRaw = Join-Path $results "34_hashmyfiles_results_raw.csv"
$csv = Join-Path $results "34_hashmyfiles_results.csv"
$toolLog = Join-Path $results "32_hashmyfiles_tool_integrity.txt"
$outputLog = Join-Path $results "33_hashmyfiles_command_output.txt"
$screenshot = Join-Path $screenshots "HashMyFiles_Task1_hash_verification.png"

New-Item -ItemType Directory -Force -Path $results, $screenshots, $work, $toolDir | Out-Null
# Give the native GUI enough desktop width to show the full filename and SHA-256 columns.
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class CPS6004Display {
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    public struct DEVMODE {
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string dmDeviceName;
        public short dmSpecVersion;
        public short dmDriverVersion;
        public short dmSize;
        public short dmDriverExtra;
        public int dmFields;
        public int dmPositionX;
        public int dmPositionY;
        public int dmDisplayOrientation;
        public int dmDisplayFixedOutput;
        public short dmColor;
        public short dmDuplex;
        public short dmYResolution;
        public short dmTTOption;
        public short dmCollate;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string dmFormName;
        public short dmLogPixels;
        public int dmBitsPerPel;
        public int dmPelsWidth;
        public int dmPelsHeight;
        public int dmDisplayFlags;
        public int dmDisplayFrequency;
        public int dmICMMethod;
        public int dmICMIntent;
        public int dmMediaType;
        public int dmDitherType;
        public int dmReserved1;
        public int dmReserved2;
        public int dmPanningWidth;
        public int dmPanningHeight;
    }
    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    public static extern int EnumDisplaySettings(string deviceName, int modeNum, ref DEVMODE devMode);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    public static extern int ChangeDisplaySettings(ref DEVMODE devMode, int flags);
    [DllImport("user32.dll")]
    public static extern int GetSystemMetrics(int index);
    public static bool SetResolution(int width, int height) {
        DEVMODE mode = new DEVMODE();
        mode.dmSize = (short)Marshal.SizeOf(typeof(DEVMODE));
        if (EnumDisplaySettings(null, -1, ref mode) == 0) return false;
        mode.dmPelsWidth = width;
        mode.dmPelsHeight = height;
        mode.dmFields = 0x00080000 | 0x00100000;
        int result = ChangeDisplaySettings(ref mode, 0);
        return result == 0 || result == 1;
    }
}
"@
try {
    $changed = [CPS6004Display]::SetResolution(1600, 900)
    Start-Sleep -Seconds 3
    Write-Host ("HashMyFiles capture desktop: " + [CPS6004Display]::GetSystemMetrics(0) + "x" + [CPS6004Display]::GetSystemMetrics(1) + "; changed=" + $changed)
} catch {
    Write-Warning "Could not change runner display resolution; retaining the native HashMyFiles capture at the available resolution."
}
if (-not (Test-Path $archive)) { throw "Assessment dataset archive missing: $archive" }

$datasetRoot = Join-Path $work "dataset"
if (Test-Path $datasetRoot) { Remove-Item -Recurse -Force $datasetRoot }
New-Item -ItemType Directory -Force -Path $datasetRoot | Out-Null
Expand-Archive -LiteralPath $archive -DestinationPath $datasetRoot -Force
$dataset = Join-Path $datasetRoot "CPS6004_Assessment1_St Marys_Dataset"
$sample = Join-Path $dataset "Task1_Evidence_Sample.txt"
$copy = Join-Path $work "Task1_Evidence_Sample_working_copy.txt"
if (-not (Test-Path $sample)) { throw "Task1 evidence sample missing after extraction." }
Copy-Item -LiteralPath $sample -Destination $copy -Force

Invoke-WebRequest -Uri "https://www.nirsoft.net/utils/hashmyfiles-x64.zip" -OutFile $toolZip
if (Test-Path $toolDir) { Remove-Item -Recurse -Force $toolDir }
New-Item -ItemType Directory -Force -Path $toolDir | Out-Null
Expand-Archive -LiteralPath $toolZip -DestinationPath $toolDir -Force
if (-not (Test-Path $toolExe)) { throw "HashMyFiles.exe not found in official download." }

$toolZipHash = (Get-FileHash -LiteralPath $toolZip -Algorithm SHA256).Hash
$exeHash = (Get-FileHash -LiteralPath $toolExe -Algorithm SHA256).Hash
$exeVersion = (Get-Item -LiteralPath $toolExe).VersionInfo.ProductVersion
@(
    "HashMyFiles provenance and native Windows execution"
    "Official product page: https://www.nirsoft.net/utils/hash_my_files.html"
    "Official 64-bit download: https://www.nirsoft.net/utils/hashmyfiles-x64.zip"
    "Publisher version: 2.52"
    "Executable file version: $exeVersion"
    "Runner: Windows Server 2022 GitHub-hosted runner"
    "Downloaded archive SHA-256: $toolZipHash"
    "Executable SHA-256: $exeHash"
) | Set-Content -LiteralPath $toolLog -Encoding UTF8

$q = [char]34
$exportArgs = "/files $q$sample$q $q$copy$q /MD5 1 /SHA1 0 /CRC32 0 /SHA256 1 /SHA512 0 /SHA384 0 /scomma $q$csvRaw$q"
$exportProcess = Start-Process -FilePath $toolExe -ArgumentList $exportArgs -Wait -PassThru
if (-not (Test-Path $csvRaw)) { throw "HashMyFiles did not create the requested raw CSV export." }

$bytes = [System.IO.File]::ReadAllBytes($csvRaw)
$encoding = if ($bytes.Length -ge 2 -and $bytes[0] -eq 0xFF -and $bytes[1] -eq 0xFE) { "Unicode" } else { "UTF8" }
# HashMyFiles' /scomma export omits the header row by default. Supply the
# documented column order so date/time values are not mistaken for headers.
$headers = @(
    "FileName", "MD5", "SHA1", "CRC32", "SHA256", "SHA512", "SHA384",
    "FullPath", "ModifiedTime", "CreatedTime", "AccessedTime", "FileSize",
    "FileVersion", "ProductName", "FileAttributes", "Extension", "FileType",
    "HashingStartTime", "HashingEndTime", "HashingDuration"
)
$rows = @(Import-Csv -LiteralPath $csvRaw -Encoding $encoding -Header $headers | Where-Object { [string]$_.FullPath -ne $csvRaw })
if ($rows.Count -ne 2) { throw "Expected exactly two HashMyFiles file rows, found $($rows.Count)." }
$md5Key = "MD5"
$shaKey = "SHA256"

$expectedMD5 = (Get-FileHash -LiteralPath $sample -Algorithm MD5).Hash.ToLowerInvariant()
$expectedSHA = (Get-FileHash -LiteralPath $sample -Algorithm SHA256).Hash.ToLowerInvariant()
foreach ($row in ($rows | Select-Object -First 2)) {
    $actualMD5 = ([string]$row.PSObject.Properties[$md5Key].Value).ToLowerInvariant()
    $actualSHA = ([string]$row.PSObject.Properties[$shaKey].Value).ToLowerInvariant()
    if ($actualMD5 -ne $expectedMD5) { throw "HashMyFiles MD5 does not match independent PowerShell hash." }
    if ($actualSHA -ne $expectedSHA) { throw "HashMyFiles SHA-256 does not match independent PowerShell hash." }
}

$rows | Export-Csv -LiteralPath $csv -NoTypeInformation -Encoding utf8
@(
    "HashMyFiles command-line export completed on Windows."
    "Source file: $sample"
    "Working copy: $copy"
    "Source MD5: $expectedMD5"
    "Working-copy MD5: $expectedMD5"
    "Source SHA-256: $expectedSHA"
    "Working-copy SHA-256: $expectedSHA"
    "HashMyFiles raw CSV: $csvRaw"
    "Normalized UTF-8 CSV: $csv"
    "Result: HashMyFiles source and working-copy hashes match; independent Get-FileHash values also match."
) | Set-Content -LiteralPath $outputLog -Encoding UTF8

# Open the actual HashMyFiles desktop application with both files loaded.
$guiArgs = "/files $q$sample$q $q$copy$q /MD5 1 /SHA1 0 /CRC32 0 /SHA256 1 /SHA512 0 /SHA384 0"
$guiProcess = Start-Process -FilePath $toolExe -ArgumentList $guiArgs -PassThru
$deadline = (Get-Date).AddSeconds(90)
$handle = [IntPtr]::Zero
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 2
    $guiProcess.Refresh()
    $handle = $guiProcess.MainWindowHandle
    if ($handle -ne [IntPtr]::Zero) { break }
}
if ($handle -eq [IntPtr]::Zero) {
    Get-Process HashMyFiles -ErrorAction SilentlyContinue | Format-List * | Out-String | Add-Content $outputLog
    throw "HashMyFiles GUI window did not appear."
}

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class CPS6004Win32 {
    [StructLayout(LayoutKind.Sequential)]
    public struct RECT { public int Left; public int Top; public int Right; public int Bottom; }
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT rect);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll", CharSet=CharSet.Auto)] public static extern IntPtr FindWindowEx(IntPtr parent, IntPtr childAfter, string className, string windowName);
    [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam);
}
"@

[CPS6004Win32]::ShowWindow($handle, 3) | Out-Null
[CPS6004Win32]::SetForegroundWindow($handle) | Out-Null
Start-Sleep -Seconds 3
# Keep the evidence view focused on the filename, MD5 and full SHA-256 columns.
$listView = [CPS6004Win32]::FindWindowEx($handle, [IntPtr]::Zero, "SysListView32", $null)
if ($listView -ne [IntPtr]::Zero) {
    [CPS6004Win32]::SendMessage($listView, 0x101E, [IntPtr]0, [IntPtr]350) | Out-Null
    [CPS6004Win32]::SendMessage($listView, 0x101E, [IntPtr]1, [IntPtr]260) | Out-Null
    [CPS6004Win32]::SendMessage($listView, 0x101E, [IntPtr]2, [IntPtr]0) | Out-Null
    [CPS6004Win32]::SendMessage($listView, 0x101E, [IntPtr]3, [IntPtr]0) | Out-Null
    [CPS6004Win32]::SendMessage($listView, 0x101E, [IntPtr]4, [IntPtr]560) | Out-Null
    Start-Sleep -Seconds 2
} else {
    Write-Warning "HashMyFiles list-view control was not found; keeping the application default columns."
}
$rect = New-Object "CPS6004Win32+RECT"
if (-not [CPS6004Win32]::GetWindowRect($handle, [ref]$rect)) { throw "Could not read HashMyFiles window bounds." }
$width = $rect.Right - $rect.Left
$height = $rect.Bottom - $rect.Top
if ($width -lt 400 -or $height -lt 250) { throw ("HashMyFiles window bounds are unexpectedly small: " + $width + "x" + $height) }

Add-Type -AssemblyName System.Drawing
$bitmap = New-Object System.Drawing.Bitmap($width, $height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($rect.Left, $rect.Top, 0, 0, $bitmap.Size)
$bitmap.Save($screenshot, [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose()
$bitmap.Dispose()

$shotInfo = Get-Item -LiteralPath $screenshot
if ($shotInfo.Length -lt 1000) { throw "HashMyFiles screenshot is unexpectedly small." }
"Captured native HashMyFiles GUI screenshot: $screenshot ($($shotInfo.Length) bytes)" | Add-Content -LiteralPath $outputLog
Stop-Process -Id $guiProcess.Id -Force -ErrorAction SilentlyContinue

Write-Host "HashMyFiles Task 1 verification completed. Screenshot: $screenshot"
