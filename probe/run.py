import subprocess,sys,time,os,ctypes
from ctypes import wintypes as w
from PIL import ImageGrab
u=ctypes.windll.user32
def wins():
    out=set()
    @ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
    def cb(h,_):
        if u.IsWindowVisible(h):
            t=ctypes.create_unicode_buffer(200); c=ctypes.create_unicode_buffer(200); u.GetWindowTextW(h,t,200); u.GetClassNameW(h,c,200); out.add((h,t.value,c.value))
        return True
    u.EnumWindows(cb,0); return out
d=r"C:\Test Ordner - mit Leer"; os.makedirs(d,exist_ok=True); os.makedirs("shots",exist_ok=True)
for ext in ("mmap","txt"):
    f=os.path.join(d,"Org Chart (1)."+ext); open(f,"w").write("x")
    for m in ("openas","openas_idlist","shopenwith_4","shopenwith_7","rundll_quoted","rundll_raw","launcher_ext","launcher_path"):
        b=wins(); p=subprocess.Popen([sys.executable,"probe/call.py",m,f],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        time.sleep(7)
        new=[x[1:] for x in wins()-b]
        try: ImageGrab.grab().save(f"shots/{ext}_{m}.png")
        except Exception as e: print("shot",e)
        for x in ("OpenWith.exe","rundll32.exe","notepad.exe","SystemSettings.exe"): subprocess.run(["taskkill","/f","/im",x],capture_output=True)
        time.sleep(1); alive=p.poll() is None; p.kill(); print(f"[{ext} {m}] alive={alive} new={new} out={p.communicate()[0].decode(errors='replace').strip()[-400:]}",flush=True)
