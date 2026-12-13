"""Divergence pass 9a, diagnostic only. Runs research/lite_cv.py unchanged, but with a build-like warming path: every
two-SSP driver fit is replaced by the fit on all three SSPs (in-sample GMST of the held-out run, as the SSP2-4.5 build
interpolates), with Driver.keys reset to the two training runs so that the shared early anomaly still comes from the
training runs only. Same arguments as lite_cv.py (use a tag starting with d9a_). D9A_INS=0 turns the patch off."""
import os, runpy, sys
sys.path.insert(0, "src")
import driver

_fit = driver.Driver.fit


def fit(self, keys):
    keys = list(keys)
    if len(keys) == 2 and os.environ.get("D9A_INS", "1") == "1":
        _fit(self, driver.SSPS)
        self.keys = keys
        return self
    return _fit(self, keys)


driver.Driver.fit = fit
sys.argv = ["research/lite_cv.py"] + sys.argv[1:]
runpy.run_path("research/lite_cv.py", run_name="__main__")
