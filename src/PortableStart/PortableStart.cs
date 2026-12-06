using System;
using System.IO;
using System.Diagnostics;
using System.Collections.Generic;
using System.Text;
using System.Security.Cryptography;
using System.Web.Script.Serialization;
using System.Threading;
class PortableStart {
 static string Home=AppDomain.CurrentDomain.BaseDirectory.TrimEnd(Path.DirectorySeparatorChar);
 static JavaScriptSerializer Json=new JavaScriptSerializer { MaxJsonLength=Int32.MaxValue };
 static string Hash(string p) {using(var s=File.OpenRead(p))using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(s)).Replace("-","").ToLowerInvariant();}
 static string Inner(string s) {string q=Json.Serialize(s);return q.Substring(1,q.Length-2);}
 static void Save(string p,string text) {
  string tmp=p+".portable-"+Guid.NewGuid().ToString("N")+".tmp";
  File.WriteAllText(tmp,text,new UTF8Encoding(false));
  if(File.Exists(p)) File.Replace(tmp,p,null); else File.Move(tmp,p);
 }
 static void Prepare() {
  if(Hash(Path.Combine(Home,"Mse6Reader-0.8.6.exe"))!="59b49b19efbd0b49e104a04ec5d4c4b89b709889ef6338af0126aa755359789e")throw new Exception("Reader EXE hash mismatch. Restore the original package.");
  foreach(var p in Process.GetProcessesByName("Mse6Reader-0.8.6")) {
   try {if(String.Equals(p.MainModule.FileName,Path.Combine(Home,"Mse6Reader-0.8.6.exe"),StringComparison.OrdinalIgnoreCase))throw new InvalidOperationException("Reader is already running in this folder. Close it before relaunching.");}
   catch(System.ComponentModel.Win32Exception) {throw new Exception("Cannot check running Reader process; close Reader before relaunching.");}
  }
  string marker=Path.Combine(Home,"portable-location.txt");
  if(!File.Exists(marker))throw new Exception("portable-location.txt is missing. Extract the whole package.");
  string old=File.ReadAllText(marker,Encoding.UTF8).Trim();
  if(String.IsNullOrEmpty(old)||!Path.IsPathRooted(old))throw new Exception("Invalid old package location.");
  int count=0;
  if(!String.Equals(old,Home,StringComparison.Ordinal)) {
   foreach(string folder in new[]{"output","analysis"}) {
    string dir=Path.Combine(Home,folder);if(!Directory.Exists(dir))continue;
    foreach(string f in Directory.GetFiles(dir,"*",SearchOption.AllDirectories)) {
     if(!(f.EndsWith(".json",StringComparison.OrdinalIgnoreCase)||f.EndsWith(".jsonl",StringComparison.OrdinalIgnoreCase)))continue;
     string before=File.ReadAllText(f,Encoding.UTF8);
     string after=before.Replace(Inner(old+"\\"),Inner(Home+"\\")).Replace(Inner(old+"/"),Inner(Home+"/"));
     if(after!=before) {Save(f,after);count++;}
    }
   }
   Save(marker,Home);
  }
  Console.WriteLine("Prepared: "+Home+"; relocated files="+count);
 }
 static int Check() {
  string exe=Path.Combine(Home,"Mse6Reader-0.8.6.exe");
  var assembly=System.Reflection.Assembly.LoadFrom(exe);
  foreach(var reference in assembly.GetReferencedAssemblies()) System.Reflection.Assembly.Load(reference);
  if(assembly.GetType("MseReader.MainForm",false)==null || assembly.GetType("MseReader.CalibrationWriteForm",false)==null)
   throw new Exception("Reader application types are missing.");
  string dir=Path.Combine(Home,"portable-checks",DateTime.Now.ToString("yyyyMMdd_HHmmss")+"_"+Guid.NewGuid().ToString("N").Substring(0,8));
  Directory.CreateDirectory(dir);
  var report=new Dictionary<string,object>();
  report["stage"]="package-runtime-verified";report["readerSha256"]=Hash(exe);
  report["runtimeVersion"]=Environment.Version.ToString();report["processBits"]=IntPtr.Size*8;
  report["hardwareAccessed"]=false;report["ecuDataRequired"]=false;report["ecuWritePreflightPerformed"]=false;
  report["message"]="Software integrity and runtime dependencies verified. No ECU backup or write record was used.";
  Save(Path.Combine(dir,"runtime-check.json"),Json.Serialize(report));
  Console.WriteLine("Package runtime check PASSED; no ECU data required; no ECU write preflight performed.");
  return 0;
 }
 static int Main(string[] args) {
  try {
   bool owned;using(var mutex=new Mutex(true,"Local\\Mse6PortableStart",out owned)) {
    if(!owned)throw new Exception("Another portable launcher is running.");
    try {Prepare();if(args.Length==1&&args[0]=="--prepare-only")return 0;if(args.Length==1&&args[0]=="--check")return Check();if(args.Length!=0)return 2;
     Process.Start(new ProcessStartInfo(Path.Combine(Home,"Mse6Reader-0.8.6.exe")) {WorkingDirectory=Home,UseShellExecute=true});return 0;
    } finally {mutex.ReleaseMutex();}
   }
  }catch(Exception e){Console.Error.WriteLine(e.Message);File.WriteAllText(Path.Combine(Home,"portable-start-error.txt"),e.ToString());if(args.Length==0)System.Windows.Forms.MessageBox.Show(e.Message,"Mse6Reader portable start");return 1;}
 }
}
