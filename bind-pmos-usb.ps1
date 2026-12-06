# Binds Google's signed "Android Bootloader Interface" driver to the Nokia 5 fastboot device
# (USB\VID_2E04&PID_C009), then reads bootloader variables. Run elevated, 64-bit PowerShell.
$root = 'C:\Users\Darhanelo\Desktop\Nokia5'
$inf  = "$root\google-usb-driver\usb_driver\android_winusb.inf"
$log  = "$root\driver-install.log"
$id   = 'USB\VID_2E04&PID_C009\D1AGAD1761517235'
$fastboot = 'C:\Users\Darhanelo\AppData\Local\Microsoft\WinGet\Packages\Google.PlatformTools_Microsoft.Winget.Source_8wekyb3d8bbwe\platform-tools\fastboot.exe'

function Write-Log($m) { $line = "{0:HH:mm:ss} {1}" -f (Get-Date), $m; Write-Host $line; Add-Content $log $line -Encoding utf8 }

Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Text;

public static class DrvBind {
  [StructLayout(LayoutKind.Sequential)] public struct DEVINFO { public uint cbSize; public Guid ClassGuid; public uint DevInst; public IntPtr Reserved; }
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)] public struct INSTALLPARAMS {
    public uint cbSize; public uint Flags; public uint FlagsEx; public IntPtr hwndParent; public IntPtr Handler; public IntPtr Context;
    public IntPtr FileQueue; public UIntPtr ClassReserved; public uint Reserved;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst=260)] public string DriverPath; }
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)] public struct DRVINFO {
    public uint cbSize; public uint DriverType; public UIntPtr Reserved;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst=256)] public string Description;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst=256)] public string MfgName;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst=256)] public string ProviderName;
    public uint DateLow; public uint DateHigh; public ulong Version; }

  [DllImport("setupapi.dll", SetLastError=true)] static extern IntPtr SetupDiCreateDeviceInfoList(IntPtr guid, IntPtr hwnd);
  [DllImport("setupapi.dll", SetLastError=true, CharSet=CharSet.Unicode)] static extern bool SetupDiOpenDeviceInfoW(IntPtr set, string id, IntPtr hwnd, uint flags, ref DEVINFO data);
  [DllImport("setupapi.dll", SetLastError=true, CharSet=CharSet.Unicode)] static extern bool SetupDiInstallClassW(IntPtr hwnd, string inf, uint flags, IntPtr queue);
  [DllImport("setupapi.dll", SetLastError=true)] static extern bool SetupDiSetDeviceRegistryPropertyW(IntPtr set, ref DEVINFO data, uint prop, byte[] buf, uint size);
  [DllImport("setupapi.dll", SetLastError=true, CharSet=CharSet.Unicode)] static extern bool SetupDiGetDeviceInstallParamsW(IntPtr set, ref DEVINFO data, ref INSTALLPARAMS p);
  [DllImport("setupapi.dll", SetLastError=true, CharSet=CharSet.Unicode)] static extern bool SetupDiSetDeviceInstallParamsW(IntPtr set, ref DEVINFO data, ref INSTALLPARAMS p);
  [DllImport("setupapi.dll", SetLastError=true)] static extern bool SetupDiBuildDriverInfoList(IntPtr set, ref DEVINFO data, uint type);
  [DllImport("setupapi.dll", SetLastError=true, CharSet=CharSet.Unicode)] static extern bool SetupDiEnumDriverInfoW(IntPtr set, ref DEVINFO data, uint type, uint index, ref DRVINFO drv);
  [DllImport("setupapi.dll")] static extern bool SetupDiDestroyDeviceInfoList(IntPtr set);
  [DllImport("newdev.dll", SetLastError=true)] static extern bool DiInstallDevice(IntPtr hwnd, IntPtr set, ref DEVINFO data, ref DRVINFO drv, uint flags, out bool reboot);

  static void Check(bool ok, string what) { if (!ok) { int e = Marshal.GetLastWin32Error(); throw new Exception(what + ": 0x" + e.ToString("X8") + " " + new Win32Exception(e).Message); } }

  public static string Bind(string instanceId, string inf, string wanted) {
    IntPtr set = SetupDiCreateDeviceInfoList(IntPtr.Zero, IntPtr.Zero);
    Check(set != new IntPtr(-1), "CreateDeviceInfoList");
    try {
      var dev = new DEVINFO(); dev.cbSize = (uint)Marshal.SizeOf(typeof(DEVINFO));
      Check(SetupDiOpenDeviceInfoW(set, instanceId, IntPtr.Zero, 0, ref dev), "OpenDeviceInfo");
      
      byte[] guid = Encoding.Unicode.GetBytes("{36fc9e60-c465-11cf-8056-444553540000}\0");
      Check(SetupDiSetDeviceRegistryPropertyW(set, ref dev, 8, guid, (uint)guid.Length), "SetClassGuid");
      var p = new INSTALLPARAMS(); p.cbSize = (uint)Marshal.SizeOf(typeof(INSTALLPARAMS));
      Check(SetupDiGetDeviceInstallParamsW(set, ref dev, ref p), "GetInstallParams");
      p.Flags |= 0x00010000; p.FlagsEx |= 0x00000800; p.DriverPath = inf;
      Check(SetupDiSetDeviceInstallParamsW(set, ref dev, ref p), "SetInstallParams");
      Check(SetupDiBuildDriverInfoList(set, ref dev, 1), "BuildDriverInfoList");
      for (uint i = 0; ; i++) {
        var d = new DRVINFO(); d.cbSize = (uint)Marshal.SizeOf(typeof(DRVINFO));
        if (!SetupDiEnumDriverInfoW(set, ref dev, 1, i, ref d)) break;
        if (d.Description == wanted) {
          bool reboot;
          Check(DiInstallDevice(IntPtr.Zero, set, ref dev, ref d, 0, out reboot), "DiInstallDevice");
          return "installed, reboot needed: " + reboot;
        }
      }
      throw new Exception("driver '" + wanted + "' not found in INF");
    } finally { SetupDiDestroyDeviceInfoList(set); }
  }
}
'@

$id = 'USB\VID_18D1&PID_D001\POSTMARKETOS'
$ok=$false
foreach ($name in 'Составное USB устройство','USB Composite Device') {
  try { Write-Log "composite bind: $([DrvBind]::Bind($id, 'C:\Windows\INF\usb.inf', $name))"; $ok=$true; break }
  catch { Write-Log "composite bind '$name' failed: $($_.Exception.Message)" }
}
Start-Sleep -Seconds 6
Write-Log '--- end composite'
