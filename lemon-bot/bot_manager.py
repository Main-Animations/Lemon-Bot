import sys, os, subprocess, signal, time, ctypes

BOT_DIR = os.path.dirname(os.path.abspath(__file__))
PID_FILE = os.path.join(BOT_DIR, '.bot_pid')

def is_running():
    if not os.path.exists(PID_FILE):
        return False
    try:
        with open(PID_FILE, 'r') as f:
            pid = int(f.read().strip())
        if sys.platform == 'win32':
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.OpenProcess(0x100000, False, pid)
            if handle:
                kernel32.CloseHandle(handle)
                return True
            return False
        else:
            os.kill(pid, 0)
            return True
    except:
        cleanup()
        return False

def cleanup():
    try: os.remove(PID_FILE)
    except: pass

def start():
    if is_running():
        print("already_running")
        return
    proc = subprocess.Popen(
        [sys.executable, 'main.py'],
        cwd=BOT_DIR,
        stdout=open(os.path.join(BOT_DIR, 'bot.log'), 'a'),
        stderr=subprocess.STDOUT,
    )
    with open(PID_FILE, 'w') as f:
        f.write(str(proc.pid))
    print(f"started:{proc.pid}")

def stop():
    if sys.platform == 'win32':
        # Try graceful shutdown via signal first
        if os.path.exists(PID_FILE):
            try:
                with open(PID_FILE, 'r') as f:
                    pid = int(f.read().strip())
                # Send Ctrl+C event for graceful shutdown
                subprocess.run(['taskkill', '/PID', str(pid)], capture_output=True, timeout=3)
                time.sleep(2)
            except: pass
        # Force kill any remaining main.py processes
        try:
            subprocess.run(
                ['powershell', '-NoProfile', '-Command',
                 'Get-CimInstance Win32_Process -Filter "Name=\'python.exe\'" | '
                 'Where-Object { $_.CommandLine -like \'*main.py*\' } | '
                 'ForEach-Object { Stop-Process -Id $_.ProcessId -Force }'],
                capture_output=True, timeout=5
            )
        except: pass
    else:
        if os.path.exists(PID_FILE):
            try:
                with open(PID_FILE, 'r') as f:
                    pid = int(f.read().strip())
                os.kill(pid, signal.SIGTERM)
                time.sleep(2)
                try: os.kill(pid, signal.SIGKILL)
                except: pass
            except: pass
    cleanup()
    print("stopped")

def status():
    print("running" if is_running() else "stopped")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"start": start, "stop": stop, "status": status}.get(cmd, status)()
