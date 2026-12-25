import ctypes,os,sys,threading,time,uuid,winreg,subprocess
from ctypes import wintypes as w
import tkinter as tk
from PIL import ImageGrab
u=ctypes.windll.user32
@ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
def mini(h,_):
    c=ctypes.create_unicode_buffer(99); u.GetClassNameW(h,c,99)
    if u.IsWindowVisible(h) and c.value in("CASCADIA_HOSTING_WINDOW_CLASS","ConsoleWindowClass"): u.ShowWindow(h,6)
    return True
u.EnumWindows(mini,0)
d=r"C:\Test Ordner - mit Leer"; os.makedirs(d,exist_ok=True); os.makedirs("shots",exist_ok=True)
root=tk.Tk(); root.geometry("500x300+60+60"); root.title("PanePilot Probe"); root.update()
hw=int(root.wm_frame(),16)
def click(x,y): u.SetCursorPos(x,y); u.mouse_event(2,0,0,0,0); u.mouse_event(4,0,0,0,0)
def key(k): u.keybd_event(k,0,0,0); u.keybd_event(k,0,2,0); time.sleep(.4)
def pump(s):
    e=time.time()+s
    while time.time()<e: root.update(); time.sleep(.02)
def launch(arg,flags,out):
    ole=ctypes.OleDLL("ole32"); ole.CoInitializeEx(None,2)
    try:
        k=winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r"SOFTWARE\Microsoft\Windows\CurrentVersion\OpenWith")
        clsid=winreg.QueryValueEx(k,"OpenWithLauncher")[0]
        g=lambda s:(ctypes.c_byte*16).from_buffer_copy(uuid.UUID(s).bytes_le)
        p=ctypes.c_void_p(); ole.CoCreateInstance(g(clsid),None,4,g("6A283FE2-ECFA-4599-91C4-E80957137B26"),ctypes.byref(p))
        u.AllowSetForegroundWindow(-1)
        vt=ctypes.cast(ctypes.cast(p,ctypes.POINTER(ctypes.c_void_p))[0],ctypes.POINTER(ctypes.c_void_p))
        f=ctypes.WINFUNCTYPE(ctypes.c_long,ctypes.c_void_p,w.HWND,w.LPCWSTR,ctypes.c_int)(vt[3])
        out.append(hex(f(p,hw,arg,flags)&0xffffffff))
    except Exception as e: out.append(repr(e))
def uc(ext):
    r={}
    for n in("UserChoice","UserChoiceLatest\\ProgId"):
        try: r[n]=winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,rf"Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\{ext}\{n}"),"ProgId")[0]
        except OSError: r[n]=None
    b=ctypes.create_unicode_buffer(500); n=w.DWORD(500); h=ctypes.windll.shlwapi.AssocQueryStringW(0,2,ext,None,b,ctypes.byref(n)); r["assoc_exe"]=(hex(h&0xffffffff),b.value)
    n=w.DWORD(500); b=ctypes.create_unicode_buffer(500); h=ctypes.windll.shlwapi.AssocQueryStringW(0,4,ext,None,b,ctypes.byref(n)); r["assoc_name"]=(hex(h&0xffffffff),b.value)
    return r
for ext in(".mmap",".txt"):
    f=os.path.join(d,"Org Chart (1)"+ext); open(f,"w").write("x")
    print("before",ext,uc(ext),flush=True)
    for nm,arg in(("ext",ext),("path",f)):
        click(200,200); pump(.5); out=[]
        threading.Thread(target=launch,args=(arg,0x2004,out),daemon=True).start(); pump(7)
        ImageGrab.grab().save(f"shots/{ext[1:]}_{nm}_1.png")
        if nm=="path":
            for k in((0x28,0x28,0x0D) if ext==".txt" else (0x09,0x28,0x20)): key(k); pump(.3)
            pump(1); ImageGrab.grab().save(f"shots/{ext[1:]}_{nm}_2.png")
            for k in(0x09,0x09,0x0D): key(k); pump(.3)
            pump(3); ImageGrab.grab().save(f"shots/{ext[1:]}_{nm}_3.png")
        else: key(0x1B); pump(2)
        print(ext,nm,"ret",out,uc(ext),subprocess.run(["tasklist","/fi","imagename eq OpenWith.exe","/nh"],capture_output=True,text=True).stdout.strip()[:120],flush=True)
        subprocess.run(["taskkill","/f","/im","OpenWith.exe"],capture_output=True); pump(1)
