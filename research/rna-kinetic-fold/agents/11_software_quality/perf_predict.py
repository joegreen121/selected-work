"""AUD-004: time + peak memory (Windows PeakWorkingSetSize) of predict() for long sequences."""
import ctypes, json, random, sys, time
from ctypes import wintypes
from rnakf.prediction.pipeline import PredictionRequest, predict


def peak_mb():
    class PMC(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t), ("a", ctypes.c_size_t), ("b", ctypes.c_size_t),
                    ("c", ctypes.c_size_t), ("d", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t)]
    pmc = PMC(); pmc.cb = ctypes.sizeof(PMC)
    k32 = ctypes.WinDLL("kernel32"); psapi = ctypes.WinDLL("psapi")
    k32.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb)
    return pmc.PeakWorkingSetSize / 1e6


n, ns = int(sys.argv[1]), int(sys.argv[2])
random.seed(0)
seq = "".join(random.choice("ACGU") for _ in range(n))
t0 = time.time()
r = predict(PredictionRequest(sequence=seq, n_samples=ns, seed=1))
dt = time.time() - t0
print(f"n={n} n_samples={ns} time={dt:.1f}s peak_wset={peak_mb():.0f}MB json={len(json.dumps(r))/1e6:.1f}MB")
