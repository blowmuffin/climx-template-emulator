"""Divergence pass 10a, diagnostic only. Runs research/lite_cv.py unchanged, but every driver fit uses the box time
scales in D10A_TAUS (comma list, default "4,250": two boxes) instead of src/driver.py's (2, 8, 30, 120, 500). The
SSP2-4.5 build path moves <= 0.004 K with this change (research/d10a_path.py); the 126 LOSO path error falls from
+0.127 / +0.085 K (2045-72 / 2073-2100) to +0.077 / +0.059 K. Same arguments as lite_cv.py (use a tag d10a_...)."""
import os, runpy, sys
sys.path.insert(0, "src")
import driver

taus = tuple(float(x) for x in os.environ.get("D10A_TAUS", "4,250").split(","))
_init = driver.Driver.__init__


def init(self, taus_=None, *a, **k):
    _init(self, taus, *a, **k)


driver.Driver.__init__ = init
sys.argv = ["research/lite_cv.py"] + sys.argv[1:]
runpy.run_path("research/lite_cv.py", run_name="__main__")
