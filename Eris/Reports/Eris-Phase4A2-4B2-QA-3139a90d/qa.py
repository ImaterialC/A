import datetime
import pathlib
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent
ADB = r"C:\[Emulator]\MuMuPlayerGlobal\nx_main\adb.exe"
SERIAL = "127.0.0.1:16384"

def adb(*args, capture=True):
    command = [ADB, "-s", SERIAL, *args]
    with (ROOT / "commands.log").open("a", encoding="utf-8") as log:
        print(datetime.datetime.now().astimezone().isoformat(), subprocess.list2cmdline(command), file=log)
    return subprocess.run(command, check=True, capture_output=capture).stdout

def snapshot(label):
    (ROOT / f"{label}.png").write_bytes(adb("exec-out", "screencap", "-p"))
    adb("shell", "uiautomator", "dump", "/sdcard/eris-qa-window.xml")
    xml = adb("exec-out", "cat", "/sdcard/eris-qa-window.xml")
    (ROOT / f"{label}.xml").write_bytes(xml)
    for item in ET.fromstring(xml).iter("node"):
        p = item.attrib
        if p.get("text") or p.get("content-desc") or p.get("checkable") == "true":
            print(p["bounds"], p["text"], p["content-desc"], "enabled=" + p["enabled"], "checked=" + p["checked"])

if sys.argv[1] == "capture":
    snapshot(sys.argv[2])
else:
    result = adb(*sys.argv[1:])
    if result:
        print(result.decode("utf-8", errors="replace"), end="")

