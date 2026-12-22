import ctypes, os, subprocess, sys, urllib.request
from pathlib import Path
import pywintypes, servicemanager, win32con, win32event, win32process, win32profile
import win32security, win32service, win32serviceutil, win32ts

NAME, EXE = "ZedepeRemote", sys.executable
DIR = Path(EXE).parent


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True)


def spawn(session):
    try:
        token = win32ts.WTSQueryUserToken(session)
    except pywintypes.error:
        return None
    if win32security.GetTokenInformation(token, win32security.TokenElevationType) == 3:
        token = win32security.GetTokenInformation(token, win32security.TokenLinkedToken)
    si = win32process.STARTUPINFO()
    si.lpDesktop = "winsta0\\default"
    flags = win32con.CREATE_NO_WINDOW | win32con.CREATE_UNICODE_ENVIRONMENT
    env = win32profile.CreateEnvironmentBlock(token, False)
    return win32process.CreateProcessAsUser(token, EXE, f'"{EXE}" agent', None, None, False,
                                            flags, env, str(DIR), si)[0]


class Service(win32serviceutil.ServiceFramework):
    _svc_name_ = _svc_display_name_ = NAME

    def __init__(self, args):
        super().__init__(args)
        self.halt = win32event.CreateEvent(None, True, False, None)

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.halt)

    def SvcDoRun(self):
        proc, current = None, None
        while win32event.WaitForSingleObject(self.halt, 3000) == win32event.WAIT_TIMEOUT:
            session = win32ts.WTSGetActiveConsoleSessionId()
            alive = proc and win32process.GetExitCodeProcess(proc) == 259
            if alive and session == current:
                continue
            if alive:
                win32process.TerminateProcess(proc, 0)
            proc, current = spawn(session), session
        if proc:
            win32process.TerminateProcess(proc, 0)


def stop():
    sh("sc", "stop", NAME)
    sh("sc", "delete", NAME)
    sh("taskkill", "/F", "/IM", "zr.exe", "/FI", f"PID ne {os.getpid()}")
    sh("netsh", "advfirewall", "firewall", "delete", "rule", f"name={NAME}")


def start():
    pin = ""
    for line in (DIR / ".env").read_text("utf-8-sig").splitlines():
        if line.startswith("PIN="):
            pin = line[4:].strip()
    if not (pin.isdigit() and len(pin) >= 6):
        print("PIN must be at least 6 digits. Set it, then run zr start again.")
        subprocess.Popen(["notepad", str(DIR / ".env")])
        return
    stop()
    sh("netsh", "advfirewall", "firewall", "add", "rule", f"name={NAME}", "dir=in",
       "action=allow", f"program={EXE}", "profile=private")
    sh("sc", "create", NAME, "binPath=", f'"{EXE}" service', "start=", "auto")
    sh("sc", "failure", NAME, "reset=", "60", "actions=", "restart/5000")
    result = sh("sc", "start", NAME)
    print("Zedepe Remote started." if result.returncode == 0 else result.stdout)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "agent":
        sys.stdout = sys.stderr = open(DIR / "zr.log", "w", buffering=1, encoding="utf-8")
        import app
        app.main()
    elif cmd == "service":
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(Service)
        servicemanager.StartServiceCtrlDispatcher()
    elif cmd in ("start", "stop", "config"):
        if not ctypes.windll.shell32.IsUserAnAdmin():
            ctypes.windll.shell32.ShellExecuteW(None, "runas", EXE, cmd + " --pause", None, 1)
            return
        if cmd == "start":
            start()
        elif cmd == "stop":
            stop()
            print("Zedepe Remote stopped.")
        else:
            subprocess.Popen(["notepad", str(DIR / ".env")])
        if "--pause" in sys.argv:
            input("Press Enter to close")
    elif cmd == "status":
        lines = (DIR / ".env").read_text("utf-8-sig").splitlines()
        port = next((l[5:].strip() for l in lines if l.startswith("PORT=")), "80")
        print("Service:", "running" if "RUNNING" in sh("sc", "query", NAME).stdout else "stopped")
        try:
            ok = urllib.request.urlopen(f"http://127.0.0.1:{port}/ping", timeout=3).read() == b"zedepe"
        except Exception:
            ok = False
        print(f"Panel on port {port}:", "OK" if ok else f"NOT running (port may be used by another app, see {DIR / 'zr.log'})")
    elif cmd == "uninstall":
        os.startfile(DIR / "unins000.exe")
    else:
        print("Commands: zr start | stop | status | config | uninstall")


main()
