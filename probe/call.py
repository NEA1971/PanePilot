import ctypes, sys, subprocess, uuid, winreg
from ctypes import wintypes as w
m, path = sys.argv[1], sys.argv[2]
ole=ctypes.OleDLL("ole32"); ole.CoInitializeEx(None, 2)
class SEI(ctypes.Structure):
    _fields_=[("cbSize",w.DWORD),("fMask",w.ULONG),("hwnd",w.HWND),("lpVerb",w.LPCWSTR),("lpFile",w.LPCWSTR),("lpParameters",w.LPCWSTR),("lpDirectory",w.LPCWSTR),("nShow",ctypes.c_int),("hInstApp",w.HINSTANCE),("lpIDList",ctypes.c_void_p),("lpClass",w.LPCWSTR),("hkeyClass",w.HKEY),("dwHotKey",w.DWORD),("hIcon",w.HANDLE),("hProcess",w.HANDLE)]
def shex(mask):
    s=SEI(); s.cbSize=ctypes.sizeof(s); s.fMask=mask; s.lpVerb="openas"; s.lpFile=path; s.nShow=1
    sh=ctypes.WinDLL("shell32",use_last_error=True); sh.ShellExecuteExW.argtypes=[ctypes.POINTER(SEI)]
    r=sh.ShellExecuteExW(ctypes.byref(s)); print(m,"ret",r,"err",ctypes.get_last_error(),flush=True)
if m=="openas": shex(0x100)
elif m=="openas_idlist": shex(0x100|0xC)
elif m.startswith("shopenwith"):
    class OAI(ctypes.Structure): _fields_=[("f",w.LPCWSTR),("c",w.LPCWSTR),("fl",ctypes.c_int)]
    o=OAI(path,None,int(m.split("_")[1])); sh=ctypes.WinDLL("shell32")
    print(m,"hr",hex(sh.SHOpenWithDialog(None,ctypes.byref(o))&0xffffffff),flush=True)
elif m=="rundll_quoted": subprocess.Popen(["rundll32.exe","shell32.dll,OpenAs_RunDLL",path])
elif m=="rundll_raw": subprocess.Popen("rundll32.exe shell32.dll,OpenAs_RunDLL "+path)
elif m.startswith("launcher"):
    k=winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r"SOFTWARE\Microsoft\Windows\CurrentVersion\OpenWith")
    clsid=winreg.QueryValueEx(k,"OpenWithLauncher")[0]; print("clsid",clsid,flush=True)
    c=(ctypes.c_byte*16).from_buffer_copy(uuid.UUID(clsid).bytes_le); i=(ctypes.c_byte*16).from_buffer_copy(uuid.UUID("6A283FE2-ECFA-4599-91C4-E80957137B26").bytes_le)
    p=ctypes.c_void_p(); ole.CoCreateInstance(c,None,4,i,ctypes.byref(p))
    vt=ctypes.cast(ctypes.cast(p,ctypes.POINTER(ctypes.c_void_p))[0],ctypes.POINTER(ctypes.c_void_p))
    f=ctypes.WINFUNCTYPE(ctypes.c_long,ctypes.c_void_p,w.HWND,w.LPCWSTR,ctypes.c_int)(vt[3])
    arg=path if m=="launcher_path" else "."+path.rsplit(".",1)[1]
    print(m,"hr",hex(f(p,None,arg,0x2004)&0xffffffff),flush=True)
import time; time.sleep(2)
