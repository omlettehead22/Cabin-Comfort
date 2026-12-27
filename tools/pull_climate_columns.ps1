$ErrorActionPreference = "Stop"
$d = "$HOME\Downloads"; $o = "$d\cabin_v09"; $log = "$o\progress.txt"
"Started $(Get-Date), PowerShell $($PSVersionTable.PSVersion)" | Set-Content $log
try {
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
Add-Type -TypeDefinition @'
using System; using System.IO; using System.Text; using System.Text.RegularExpressions; using System.Collections.Generic;
public static class Cabin1 {
  public static void Keep(Stream a, Stream b, string p) {
    Encoding e = Encoding.GetEncoding(28591); StreamReader r = new StreamReader(a, e); StreamWriter w = new StreamWriter(b, e);
    string l = r.ReadLine(); string[] h = l.Split('\t'); List<int> k = new List<int>();
    for (int i = 0; i < h.Length; i++) if (Regex.IsMatch(h[i], p)) k.Add(i);
    for (int n = 0; l != null; l = r.ReadLine(), n++) {
      if (n > 0 && n % 5 != 1) continue;
      string[] c = l.Split('\t'); StringBuilder s = new StringBuilder();
      for (int j = 0; j < k.Count; j++) { if (j > 0) s.Append('\t'); if (k[j] < c.Length) s.Append(c[k[j]]); }
      w.WriteLine(s.ToString()); }
    w.Flush(); } }
'@

$p = '^(Time\[s\]_RawFacilities|Dyno_Spd\[mph\]|Cell_Temp|Cell_RH|Drive_Schedule_Time|Exhaust_Bag|Distance|Cabin_|Solar_|PDM_|HVBatt_(Curr|Volt|Power)_Hioki|DCDC_|AC_Comp_|PTC_|Coolant_Heater|Batt_Heater|HVAC_|Clnt|Clmt|ClmCtr|Test_ID|HVBatt_pack_(heater|average)|HVBatt_temp_1|compressor_|fan_)|_HVAC__|veh_interior|ambient'
foreach ($n in "2019 Nissan Leaf E Plus", "2020 Chevrolet Bolt") {
  $z = [IO.Compression.ZipFile]::OpenRead("$d\$n.zip")
  $f = [IO.File]::Create("$o\$n - climate.zip"); $q = New-Object IO.Compression.ZipArchive($f, [IO.Compression.ZipArchiveMode]::Create)
  foreach ($e in $z.Entries) {
    if ($e.Name -like '*.xlsm') { [IO.Compression.ZipFileExtensions]::ExtractToFile($e, "$o\$($e.Name)", $true) }
    if ($e.Name -like '* Test Data.txt' -and $e.Length -lt 300MB) { "$n  $($e.Name)" | Tee-Object -FilePath $log -Append
      $a = $e.Open(); $b = $q.CreateEntry($e.Name).Open(); [Cabin1]::Keep($a, $b, $p); $b.Dispose(); $a.Dispose() } }
  $q.Dispose(); $f.Dispose(); $z.Dispose() }
"Finished. Tell Claude it is done." | Tee-Object -FilePath $log -Append
} catch { "STOPPED: $($_.Exception.Message) at line $($_.InvocationInfo.ScriptLineNumber)" | Tee-Object -FilePath $log -Append }
