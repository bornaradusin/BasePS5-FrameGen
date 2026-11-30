"""Upload your DLL or manage empty setting files inside /data/ps5-lsfg.

usage: python setup_console.py <console-ip> <Lossless.dll> [--port 2121]
       python setup_console.py <console-ip> --flags list | set NAME | clear NAME
       python setup_console.py <console-ip> --uninstall

DLL upload does not enable any generator or performance setting automatically.
--uninstall removes this project's data directory only.
"""
import ftplib, io, sys

DATA = "/data/ps5-lsfg"
DLL_SIZE, DLL_FNV = 7521280, 0xF472BFAC9B8E3813
FLAGS = {"mvfg", "nosuspend", "flow50", "flow75", "flow100", "off", "gens0", "gens1",
         "gate", "nobarrier", "nostale", "nocut", "nohudmask", "onecmd", "hidegens",
         "hdr", "sdr", "x2", "capture", "mv-capture", "mv-calib", "hang"}
args = sys.argv[1:]
port = 2121
if "--port" in args:
    i = args.index("--port"); port = int(args[i + 1]); del args[i:i + 2]
if len(args) < 2:
    sys.exit(__doc__)


def fnv(data):
    value = 0xCBF29CE484222325
    for byte in data:
        value = ((value ^ byte) * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return value


def entries(ftp):
    lines = []
    ftp.retrlines("LIST " + DATA, lines.append)
    return [(line[0], line.split()[-1]) for line in lines if line.strip()]


ftp = ftplib.FTP()
ftp.connect(args[0], port, timeout=20)
ftp.login()
ftp.set_pasv(True)
try:
    ftp.mkd(DATA)
except ftplib.error_perm:
    # Verify that an existing directory is accessible instead of swallowing an error.
    entries(ftp)

if args[1] == "--flags":
    present = {name for kind, name in entries(ftp) if kind != "d" and name in FLAGS}
    if len(args) < 3 or args[2] == "list":
        print("settings:", " ".join(sorted(present)) or "(none)")
    elif args[2] in ("set", "clear") and len(args) == 4 and args[3] in FLAGS:
        name = args[3]
        if args[2] == "set" and name not in present:
            ftp.storbinary("STOR " + DATA + "/" + name, io.BytesIO(b""))
        elif args[2] == "clear" and name in present:
            ftp.delete(DATA + "/" + name)
        print(name, args[2])
    else:
        sys.exit("Choose a setting: " + ", ".join(sorted(FLAGS)))
elif args[1] == "--uninstall":
    for kind, name in entries(ftp):
        if kind != "d":
            ftp.delete(DATA + "/" + name)
    ftp.rmd(DATA)
    print("removed", DATA)
else:
    with open(args[1], "rb") as source:
        dll = source.read()
    if len(dll) != DLL_SIZE or fnv(dll) != DLL_FNV:
        sys.exit("Only your Lossless Scaling 3.2.2.0 DLL is supported.")
    ftp.storbinary("STOR " + DATA + "/Lossless.dll", io.BytesIO(dll))
    print("Copied Lossless.dll. Existing mode/settings were not changed.")
ftp.quit()
