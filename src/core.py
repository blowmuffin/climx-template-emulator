"""Array-based emulator core: the same code for the lite grid (local) and the full-resolution
land-cell stores (Kaggle).

Emulator ("template mapping"): member r of target year y takes the daily fields of one training
year i (template) and moves them from the template's forcing state P_i to the target's P_y with a
per-cell, per-season response fitted on the training daily fields:
    temperature:   x' = mu(P_y) + (x - mu(P_i)) * exp(s(P_y) - s(P_i))      (mean and spread)
    precipitation: x' = x * exp(clip(h(P_y) - h(P_i)))                       (monthly scaling)
mu, s, h are linear in the predictor vector P (warming level, optionally more), fitted per cell and
calendar month and interpolated linearly to days. Indices per member, then the unweighted mean.
"""
from __future__ import annotations

import numpy as np
import torch

import fastidx as F

MONTH = np.repeat(np.arange(12), [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
TEMPS = ["tas", "tasmax", "tasmin"]
VARS = ["tas", "tasmax", "tasmin", "pr"]
KG = 86400.0         # kg m-2 s-1 -> mm/day, the official code's factor


def month_matrix() -> np.ndarray:
    """(365, 12) weights: linear interpolation between mid-month days, periodic."""
    start = np.concatenate([[0], np.cumsum([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])])
    mid = (start[:-1] + start[1:] - 1) / 2.0
    M = np.zeros((365, 12))
    for d in range(365):
        j = np.searchsorted(mid, d, side="right") - 1          # mid[j] <= d < mid[j+1]
        a, b = j % 12, (j + 1) % 12
        ma = mid[a] - (365 if j < 0 else 0)
        mb = mid[b] + (365 if j + 1 > 11 else 0)
        w = (d - ma) / (mb - ma)
        M[d, a] += 1 - w
        M[d, b] += w
    return M


# ----------------------------------------------------------------------------- scoring
class Scorer:
    """Region-wise nNSE of rnNSE.py for cell vectors. W: (n_regions, N) weights of each cell in each
    region (cos-lat for a native cell in its region; summed over the NN-upscaled children on lite)."""

    def __init__(self, W: np.ndarray):
        self.W = np.asarray(W, np.float64)

    def cells(self, truth, pred):
        """truth, pred: (Y, N) -> nNSE per cell and the valid mask."""
        t, p = np.asarray(truth, np.float64), np.asarray(pred, np.float64)
        var = t.var(0)
        mse = ((t - p) ** 2).mean(0)
        valid = var > 1e-6
        r2 = 1.0 - mse / np.maximum(var, 1e-6)
        return np.where(valid, r2 / (2.0 - r2), 0.0), valid

    def one(self, truth, pred):
        n, valid = self.cells(truth, pred)
        den = self.W @ valid.astype(np.float64)
        num = self.W @ (n * valid)
        ok = den > 0
        return float((num[ok] / den[ok]).mean()) if ok.any() else np.nan

    def score(self, truth, pred):
        """truth, pred: (Y, 15, N) -> (total, per-index array)."""
        per = np.array([self.one(truth[:, i], pred[:, i]) for i in range(truth.shape[1])])
        return float(np.nanmean(per)), per


# ----------------------------------------------------------------------------- parameter smoothing
def smooth_params(c: np.ndarray, grid=None, box: int = 0, season: bool = False) -> np.ndarray:
    """Smooth fitted response slopes c (p, 12, N) (part of model fitting; forum 759538):
    season: 1-2-1 filter over the calendar months (periodic);
    box > 0 with grid=(flat_index, nlat, nlon): mean over the (2*box+1)^2 neighbouring cells that are
    in the cell set (periodic in longitude, no wrap over the poles)."""
    c = np.asarray(c, np.float64)
    if season:
        c = 0.25 * np.roll(c, 1, 1) + 0.5 * c + 0.25 * np.roll(c, -1, 1)
    if box and grid is not None:
        idx, nlat, nlon = grid
        p, m, N = c.shape
        val = np.zeros((p * m, nlat * nlon)); val[:, idx] = c.reshape(p * m, N)
        msk = np.zeros(nlat * nlon); msk[idx] = 1.0
        val, msk = val.reshape(-1, nlat, nlon), msk.reshape(nlat, nlon)

        def boxsum(a):
            out = np.zeros_like(a)
            for dj in range(-box, box + 1):
                out += np.roll(a, dj, axis=-1)
            res = np.zeros_like(a)
            for di in range(-box, box + 1):
                if di == 0:
                    res += out
                elif di > 0:
                    res[..., di:, :] += out[..., :-di, :]
                else:
                    res[..., :di, :] += out[..., -di:, :]
            return res

        num, den = boxsum(val), boxsum(msk)
        c = (num / np.maximum(den, 1.0)).reshape(p * m, -1)[:, idx].reshape(p, m, N)
    return c


def lon_shift(c: np.ndarray, grid) -> np.ndarray:
    """Build v14 (A26) spatial control: c (..., N) on the cell set grid=(flat_index, nlat, nlon) (flat index =
    lat * nlon + lon). Each cell takes the value of the cell at the same latitude and longitude index + nlon // 2
    (periodic); where that cell is not in the set, the mean of its latitude row over the cells of the set (0 if
    the row has none)."""
    idx, nlat, nlon = grid
    idx = np.asarray(idx, np.int64)
    ilat, ilon = idx // nlon, idx % nlon
    pos = np.full(nlat * nlon, -1, np.int64)
    pos[idx] = np.arange(len(idx))
    pp = pos[ilat * nlon + (ilon + nlon // 2) % nlon]
    cnt = np.bincount(ilat, minlength=nlat).astype(np.float64)
    R = np.zeros((len(idx), nlat))
    R[np.arange(len(idx)), ilat] = 1.0 / np.maximum(cnt[ilat], 1.0)
    rowm = c @ R                                                                    # (..., nlat) row means over the set
    has = pp >= 0
    return np.where(has, c[..., np.where(has, pp, 0)], rowm[..., ilat])


# ----------------------------------------------------------------------------- response
class Response:
    """Per cell and month linear response of the monthly mean (pr: log mean) and of the log daily
    spread (temperatures) to the predictor vector P."""

    def fit(self, mean: dict, logsd: dict, P: np.ndarray, ridge: float = 0.0, weights=None, smooth=None,
            cells=None):
        """smooth: dict(grid=(flat_index, nlat, nlon), box=2, season=True, what=("logsd",) or ("logsd", "mean"))
        smooths the slopes (never the intercepts) of the named responses. cells: keep only these cells
        after fitting (and smoothing) on all of them."""
        self._smooth, self._cells = smooth or {}, cells
        P = np.asarray(P, np.float64)
        self.P0 = P.mean(0)
        A = np.concatenate([np.ones((len(P), 1)), P - self.P0], 1)
        w = np.ones(len(P)) if weights is None else np.asarray(weights, np.float64)
        Aw = A * w[:, None]
        G = Aw.T @ A + ridge * np.diag([0.0] + [1.0] * P.shape[1])
        self.S = np.linalg.solve(G, Aw.T)                                   # (p+1, n)
        self.A, self.Ginv_diag = A, np.diag(np.linalg.inv(G))
        self.M = month_matrix()
        self.mean, self.mean_m, self.mean_m_all = {}, {}, {}
        for v, a in mean.items():
            self.mean[v] = self._solve(a, "mean")                               # (p+1, 365, N) float32
            self.mean_m[v] = self._last_monthly                                 # (p+1, 12, N) numpy
            self.mean_m_all[v] = self._last_monthly_all                         # (p+1, 12, N_all): build v14 shift control
        self.logsd, self.logsd_m = {}, {}
        for v, a in logsd.items():
            self.logsd[v] = self._solve(a, "logsd")
            self.logsd_m[v] = self._last_monthly                                # (p+1, 12, N), kept for spread centring
        return self

    def _solve(self, y, what):
        n, m, N = y.shape
        y2 = y.reshape(n, -1)
        cf = np.empty((self.S.shape[0], y2.shape[1]))
        for c0 in range(0, y2.shape[1], 40000):                                # in blocks of cells: no full float64 copy
            cf[:, c0:c0 + 40000] = self.S @ y2[:, c0:c0 + 40000].astype(np.float64)
        c = cf.reshape(-1, m, N)                                               # (p+1, 12, N)
        sm = self._smooth
        if sm and what in sm.get("what", ("logsd",)):
            cs = smooth_params(c[1:], sm.get("grid"), sm.get("box", 0), sm.get("season", False))
            kappa = sm.get("kappa")
            if kappa is None:                                                  # plain smoothing
                c[1:] = cs
            else:                                                              # keep the cell's own slope where it differs
                s2 = np.empty(y2.shape[1])                                      # from its neighbourhood by more than its noise
                for c0 in range(0, y2.shape[1], 40000):
                    r = y2[:, c0:c0 + 40000].astype(np.float64) - self.A @ cf[:, c0:c0 + 40000]
                    s2[c0:c0 + 40000] = (r ** 2).sum(0) / max(n - self.A.shape[1], 1)   # residual variance per (month, cell)
                se2 = (self.Ginv_diag[1:, None] * s2[None]).reshape(-1, m, N)  # squared standard error of each slope
                d = c[1:] - cs
                lam = d ** 2 / (d ** 2 + kappa * se2 + 1e-30)
                c[1:] = cs + lam * d
        self._last_monthly_all = c.astype(np.float32)                          # (p+1, 12, N_all), before the cell subset
        if self._cells is not None:
            c = c[:, :, self._cells]
        self._last_monthly = c.astype(np.float32)                              # (p+1, 12, N), kept for pool centring
        return torch.from_numpy(np.einsum("dm,pmn->pdn", self.M, c).astype(np.float32))

    def fit_extra(self, mean: dict, e: np.ndarray, w: float, cells=None, vars=TEMPS):
        """Extra predictor that acts only on the mean shift of the temperatures (build v8: the slow part of
        the warming made orthogonal to the warming level). e (n,): its values over the fitting pool (the rows
        given to fit), orthogonal to [1, P] there, so its OLS slope in the joint fit equals the plain
        regression on e (centred) and the slopes of fit() keep their values. Stored per var as (365, N);
        apply() reads the predictor as the trailing column of Pi / Py (column len(P0)) and adds
        w x slope x (e_y - e_i) to the mean shift (under amp). Precipitation, spread, mu(P_i) and pool
        centring use fit()'s response only. A degenerate e (sd < 1e-6) gives zero slopes."""
        e = np.asarray(e, np.float64)
        e = e - e.mean()
        ee = float(e @ e)
        self.extra_ok = bool(e.std() > 1e-6)
        self.extra, self.extra_m, self.extra_w = {}, {}, float(w)
        for v in vars:
            a = mean[v]
            n, m, N = a.shape
            y2 = a.reshape(n, -1)
            c = np.zeros(y2.shape[1])
            if self.extra_ok:
                for c0 in range(0, y2.shape[1], 40000):
                    c[c0:c0 + 40000] = (e / ee) @ y2[:, c0:c0 + 40000].astype(np.float64)
            c = c.reshape(m, N)
            if cells is not None:
                c = c[:, cells]
            self.extra_m[v] = c.astype(np.float32)                                # (12, N)
            self.extra[v] = torch.from_numpy(np.einsum("dm,mn->dn", self.M, c).astype(np.float32))
        return self

    def clip_spread_slope(self, sclip: float) -> dict:
        """Build v17 (A40, plans/BUILD_v17_tilt_clip.md): the slope per K of warming level (predictor column 0, the
        level; further predictors untouched) of the fitted monthly log spread of every temperature entry of logsd
        (tas, tasmax, tasmin and their _lo / _hi halves) is clipped to [-sclip, +sclip]. The fit is in P - P0 with P0
        the pool's mean predictor row, so the intercept is the fitted log spread at the pool's mean level and is left
        as it is (that value is unchanged, as the plan asks). The daily coefficients are rebuilt from the clipped
        monthly ones with the same month-to-day matrix (mapping); logsd_m (spread centring) holds the clipped values.
        Rain has no spread response and is not touched. Idempotent. Returns the share of cell-months clipped per entry."""
        s = float(sclip)
        share = {}
        for v in list(self.logsd_m):
            c = self.logsd_m[v].astype(np.float64)                             # (p+1, 12, N)
            sl = c[1]
            share[v] = float((np.abs(sl) > s).mean())
            c[1] = np.clip(sl, -s, s)
            self.logsd_m[v] = c.astype(np.float32)
            dev = self.logsd[v].device
            self.logsd[v] = torch.from_numpy(np.einsum("dm,pmn->pdn", self.M, c).astype(np.float32)).to(dev)
        return share

    def set_tas_derived(self, on: bool = True):
        """Build v18 (A44, plans/BUILD_v18_small_options.md): apply() replaces the mapped tas by template tas + 0.5 x
        (change of tasmax + change of tasmin), per day and cell, after the centring and the spread mapping of tasmax and
        tasmin (and the A45 shift). Only GSL (and the GSL side of the saturated-cell edit, which acts after) reads tas."""
        self.tas_derived = bool(on)
        return self

    def source_offset(self, mean: dict, P_rows, flag_a, flag_b, shrink: float, cells=None, sel=None) -> dict:
        """Build v18 (A45): per cell, calendar month and temperature, offset = mean fit residual of the pool rows of
        group a in the shared level band minus that of group b in the band (residual = the row's monthly mean minus
        the fitted mean at its own predictor row). Real: a = hist rows, b = SSP rows; placebo: a = odd, b = even
        calendar years among the SSP rows. Band = levels (predictor column 0) in [max(min a', min b'), min(max a',
        max b')], where a' / b' are the band-defining groups sel=(mask_a, mask_b) (default: flag_a / flag_b; the
        placebo passes hist / SSP so the band is the real one). mean: var -> (n, 12, N_all), the statistics given to
        fit; P_rows (n, p) the fit's rows; flags (n,) bool. Fewer than 5 rows on either side in the band: offset 0
        (warning in the returned dict). Stores self.src_shift var -> (365, N) float32 = shrink x offset of the day's
        calendar month (constant over the month's days); apply() subtracts it via shift. Returns diagnostics."""
        Pr = self._p(P_rows)
        lev = Pr[:, 0]
        fa, fb = np.asarray(flag_a, bool), np.asarray(flag_b, bool)
        sa, sb = (fa, fb) if sel is None else (np.asarray(sel[0], bool), np.asarray(sel[1], bool))
        lo = max(lev[sa].min(), lev[sb].min())
        hi = min(lev[sa].max(), lev[sb].max())
        inb = (lev >= lo) & (lev <= hi)
        ia, ib = fa & inb, fb & inb
        na, nb = int(ia.sum()), int(ib.sum())
        warn = na < 5 or nb < 5
        w = ia / max(na, 1) - ib / max(nb, 1)                                         # (n,)
        dP = Pr[ia].mean(0) - Pr[ib].mean(0) if not warn else np.zeros(Pr.shape[1])
        keep = np.arange(next(iter(mean.values())).shape[2]) if cells is None else np.asarray(cells)
        mon = torch.as_tensor(MONTH, dtype=torch.long)
        self.src_shift, off_m, mabs = {}, {}, {}
        for v in TEMPS:
            a = mean[v]
            o = np.zeros((12, len(keep)))
            if not warn:
                c = self.mean_m[v].astype(np.float64)                                 # (p+1, 12, N)
                for m in range(12):
                    o[m] = w @ a[:, m, keep].astype(np.float64)
                o = o - np.einsum("p,pmn->mn", dP, c[1:])                             # fitted difference (intercepts cancel)
            off_m[v] = o
            mabs[v] = float(np.abs(o).mean())
            self.src_shift[v] = torch.from_numpy((float(shrink) * o).astype(np.float32))[mon]   # (365, N)
        return dict(band=(float(lo), float(hi)), n_a=na, n_b=nb, warn=warn, off_m=off_m, mean_abs=mabs)

    def set_halfyear(self, warm: float = 1.0, cold: float = 1.0):
        """Build v9: strength of the fitted log-spread change, one value for each cell's warm half-year and
        one for its cold half-year. Warm half-year = the six consecutive calendar months (circular) with the
        largest sum of the cell's own monthly mean tas at the mean predictor state (intercept of the fitted
        monthly mean response; per cell, so a shard gives the same assignment). Monthly strengths are carried
        to days with the response's month-to-day matrix. Stored as self.sd_str (365, N); self.warm_m (12, N)."""
        c = self.mean_m["tas"][0].astype(np.float64)                         # (12, N) climatology at P0
        win = np.stack([np.roll(c, -s, 0)[:6].sum(0) for s in range(12)])     # (12 starts, N)
        s0 = np.argmax(win, 0)                                                # first start on ties
        mon = (np.arange(12)[:, None] - s0[None, :]) % 12                     # position of month in the window
        self.warm_m = mon < 6                                                 # (12, N) bool
        sm = np.where(self.warm_m, float(warm), float(cold))
        self.sd_str = torch.from_numpy(np.einsum("dm,mn->dn", self.M, sm).astype(np.float32))
        return self

    def to(self, device):
        if getattr(self, "sd_str", None) is not None:
            self.sd_str = self.sd_str.to(device)
        self.mean = {v: a.to(device) for v, a in self.mean.items()}
        self.logsd = {v: a.to(device) for v, a in self.logsd.items()}
        if getattr(self, "q", None) is not None:
            self.q = self.q.to(device)
        if getattr(self, "extra", None) is not None:
            self.extra = {v: a.to(device) for v, a in self.extra.items()}
        if getattr(self, "src_shift", None) is not None:
            self.src_shift = {v: a.to(device) for v, a in self.src_shift.items()}
        return self

    def _p(self, P):
        """The first p entries of a predictor row (p = predictors of fit); trailing extra columns dropped."""
        return np.asarray(P, np.float64)[..., :len(self.P0)]

    def level(self, coef, P):
        """coef (p+1, 365, N), P (p,) -> (365, N) fitted field at state P."""
        dp = torch.as_tensor(self._p(P) - self.P0, dtype=torch.float32, device=coef.device)
        return coef[0] + torch.tensordot(dp, coef[1:], dims=1)

    def delta(self, coef, Pa, Pb, w=None):
        """Fitted change from Pb to Pa; w (p,): weight of each predictor's part (None: all 1)."""
        dp = self._p(Pa) - self._p(Pb)
        if w is not None:
            dp = dp * np.asarray(w, np.float64)
        dp = torch.as_tensor(dp, dtype=torch.float32, device=coef.device)
        return torch.tensordot(dp, coef[1:], dims=1)

    def centring(self, mean: dict, P_pool, picks, frac: float, src=None, cells=None, device="cpu") -> dict:
        """Pool centring (daily-field correction, one fraction for all cells and indices): for each target
        year, frac x the mean over its members of the template's monthly-mean residual from the fitted
        response at the template's own state. mean: var -> (n, 12, N_all) pool monthly means (the statistics
        given to fit); picks (Y, R) index rows of P_pool; src maps those rows to rows of mean (duplicated
        pool entries); cells: subset of N_all. Returns var -> (Y, 12, N) float32 tensors (subtract)."""
        Wt, Pbar = self._pool_weights(mean, P_pool, picks, src)
        out = {}
        for v in TEMPS:
            r = self._pool_resid(mean[v], self.mean_m[v], Wt, Pbar, cells)
            out[v] = torch.from_numpy((frac * r).astype(np.float32)).to(device)
        return out

    def _pool_weights(self, stats: dict, P_pool, picks, src=None):
        """(Y, n) member weights of each target year over the rows of the pool statistics, and the members'
        mean predictor row (Y, p). Shared by the centring methods."""
        Y, R = picks.shape
        rows = picks if src is None else np.asarray(src)[picks]
        n = next(iter(stats.values())).shape[0]
        Wt = np.zeros((Y, n))
        for y in range(Y):
            np.add.at(Wt[y], rows[y], 1.0 / R)
        return Wt, self._p(P_pool)[picks].mean(1)

    def _pool_resid(self, a, coef_m, Wt, Pbar, cells=None) -> np.ndarray:
        """(Y, 12, N) float64: members' mean of a pool statistic a (n, 12, N_all) minus the fitted monthly response
        coef_m (p+1, 12, N) at the members' states (linear in P, so the fit at the mean state)."""
        Y = Wt.shape[0]
        keep = np.arange(a.shape[2]) if cells is None else np.asarray(cells)
        mb = np.empty((Y, 12, len(keep)))
        for m in range(12):                                                                 # month by month: no float64 copy of the pool
            mb[:, m] = Wt @ a[:, m, keep].astype(np.float64)
        c = coef_m.astype(np.float64)                                                       # (p+1, 12, N)
        fit = c[0][None] + np.einsum("yp,pmn->ymn", Pbar - self.P0, c[1:])
        return mb - fit

    def centring_pr(self, mean: dict, P_pool, picks, frac: float, src=None, cells=None, device="cpu",
                    clamp: float = 0.5, reverse: bool = False, const: bool = False, shift: bool = False,
                    grid=None) -> torch.Tensor:
        """Build v13 (A18), rain centring in the log domain of the rain response: for each target year, month and
        cell c = frac x the mean over the rain members (picks of the rain path) of [template log monthly mean -
        fitted log monthly mean at the template's state], clamped to [-clamp, clamp]. The mapped daily rain is
        multiplied by exp(-c) of the day's month (pr_factor). reverse: control, target year y takes the
        correction of year Y-1-y. Build v14 (A26): const: c of every year replaced by its mean over the target
        years (per month and cell); shift: control, the field of every year shifted by half the globe in
        longitude on grid=(flat_index, nlat, nlon) of N_all (lon_shift; computed on all N_all cells of the
        set, then the subset cells is taken). Returns (Y, 12, N) float32 tensor."""
        Wt, Pbar = self._pool_weights(mean, P_pool, picks, src)
        if shift:
            assert grid is not None, "center_pr shift control needs the grid"
            c = np.clip(frac * self._pool_resid(mean["pr"], self.mean_m_all["pr"], Wt, Pbar, None), -clamp, clamp)
        else:
            c = np.clip(frac * self._pool_resid(mean["pr"], self.mean_m["pr"], Wt, Pbar, cells), -clamp, clamp)
        if reverse:
            c = c[::-1].copy()
        if const:
            c = np.broadcast_to(c.mean(0, keepdims=True), c.shape).copy()
        if shift:
            c = lon_shift(c, grid)
            if cells is not None:
                c = c[..., np.asarray(cells)]
        return torch.from_numpy(c.astype(np.float32)).to(device)

    def centring_sd(self, logsd: dict, P_pool, picks, frac: float, src=None, cells=None, device="cpu",
                    clamp: float = 0.3) -> dict:
        """Build v13 (A19), spread centring of the temperatures: for each target year, month and cell c = frac x the
        mean over the members of [template log daily spread (all days) - fitted log spread at the template's
        state], clamped to [-clamp, clamp]. apply() multiplies the spread factor by exp(-c) (both halves under asym).
        Returns var -> (Y, 12, N) float32 tensors (carried to days by _daily_corr, as the mean centring)."""
        Wt, Pbar = self._pool_weights(logsd, P_pool, picks, src)
        out = {}
        for v in TEMPS:
            c = np.clip(frac * self._pool_resid(logsd[v], self.logsd_m[v], Wt, Pbar, cells), -clamp, clamp)
            out[v] = torch.from_numpy(c.astype(np.float32)).to(device)
        return out

    def apply(self, x: dict, Pi, Py, D: int = 365, spread: bool = True, pr_clip: float = 0.7,
              amp: float = 1.0, kind: str = "both", pr_units: str = "mm", asym: bool = False,
              pw=None, pw_sd=None, corr=None, qdm: float = 0.0, corr_sd=None, pr_fac=None, shift=None) -> dict:
        """Move template fields x (var -> (365, N)) from state Pi to Py; returns the first D days.
        kind: 'both', 'T' (temperatures only) or 'P' (precipitation only). pw / pw_sd: weight of each
        predictor's part in the mean shift / the spread change (None: all 1). corr: var -> (365, N)
        subtracted from the mapped temperatures (pool centring). corr_sd: var -> (365, N), the spread factor
        is multiplied by exp(-corr_sd) (build v13 spread centring). pr_fac: (365, N) factor on the mapped rain
        (build v13 rain centring). shift: var -> (365, N) subtracted from the mapped temperatures after corr (build v18,
        A45 source offset of the template's run; None = off). Build v18 (A44): with the attribute tas_derived set
        (set_tas_derived), the mapped tas is replaced by template tas + the mean of the tasmax and tasmin changes."""
        out = {}
        xd = None
        if kind in ("both", "T") and getattr(self, "extra", None) is not None and self.extra_ok:
            p = len(self.P0)                                      # extra predictor = column p of the rows
            xd = self.extra_w * (float(np.asarray(Py, np.float64)[p]) - float(np.asarray(Pi, np.float64)[p]))
        if kind in ("both", "T"):
            for v in TEMPS:
                d = amp * self.delta(self.mean[v], Py, Pi, pw)
                if xd is not None:
                    d = d + amp * xd * self.extra[v]
                if spread and v in self.logsd:
                    mu_i = self.level(self.mean[v], Pi)
                    st = getattr(self, "sd_str", None)            # build v9: half-year strength of the spread change
                    if st is None:
                        if asym:                                  # the cold and the warm side of the distribution scale separately
                            f = torch.where(x[v] < mu_i, torch.exp(self.delta(self.logsd[v + "_lo"], Py, Pi, pw_sd)),
                                            torch.exp(self.delta(self.logsd[v + "_hi"], Py, Pi, pw_sd)))
                        else:
                            f = torch.exp(self.delta(self.logsd[v], Py, Pi, pw_sd))
                    elif asym:
                        f = torch.where(x[v] < mu_i, torch.exp(st * self.delta(self.logsd[v + "_lo"], Py, Pi, pw_sd)),
                                        torch.exp(st * self.delta(self.logsd[v + "_hi"], Py, Pi, pw_sd)))
                    else:
                        f = torch.exp(st * self.delta(self.logsd[v], Py, Pi, pw_sd))
                    if corr_sd is not None:                       # build v13: spread centring (both halves under asym)
                        f = f * torch.exp(-corr_sd[v])
                    y = mu_i + d + (x[v] - mu_i) * f
                else:
                    y = x[v] + d
                if corr is not None:
                    y = y - corr[v]
                if shift is not None:                     # build v18 (A45): source offset of the template's run
                    y = y - shift[v]
                out[v] = y[:D]
            if getattr(self, "tas_derived", False):       # build v18 (A44): tas from the mapped tasmax and tasmin
                out["tas"] = x["tas"][:D] + 0.5 * ((out["tasmax"] - x["tasmax"][:D]) + (out["tasmin"] - x["tasmin"][:D]))
        if kind in ("both", "P"):
            out["pr"] = self.apply_pr(x["pr"], Pi, Py, pr_clip, units=pr_units, qdm=qdm, fac=pr_fac)[:D]
        return out

    def apply_pr(self, pr, Pi, Py, pr_clip: float = 0.7, last4: bool = False, units: str = "mm", qdm: float = 0.0,
                 fac=None):
        """Precipitation of a template year moved from state Pi to Py. last4: pr holds only the last
        four days of the year (the tail used for 5-day sums across the year boundary). qdm > 0: quantile-
        delta mapping with that strength instead of the monthly scaling (fit_quantiles first).
        fac: None or a factor (same days as pr, or broadcastable) on the mapped field before the unit
        conversion (build v13 rain centring; dry days stay dry)."""
        if qdm:
            kg = pr * self.qdm_ratio(pr, Pi, Py, qdm, last4) / KG
        else:
            h = torch.clamp(self.delta(self.mean["pr"], Py, Pi), -pr_clip, pr_clip)
            kg = pr * torch.exp(h[-4:] if last4 else h) / KG                # the daily field as written to file
        if fac is not None:
            kg = kg * fac
        return kg if units == "kg" else kg * KG                             # mm/day exactly as the official code converts it

    def fit_quantiles(self, q: np.ndarray, cells=None, eps: float = 0.1, box: int = 0, grid=None):
        """q: (n, B, L, N_all) daily-pr quantiles of the pool years in B blocks (pr_quantiles: 4 seasons, or 12
        months with month=True); linear in P like the monthly response (same weights). Kept as (p+1, B, L, N) on
        the device of to(). box > 0 with grid=(flat_index, nlat, nlon) of N_all (build v13, A20): slopes smoothed
        in relative form, slope / (intercept clamped at 0 + eps), box mean over the (2*box+1)^2 neighbours in the
        cell set (smooth_params), times (intercept clamped at 0 + eps) again; intercepts never smoothed; before
        the cell subset is taken."""
        n = q.shape[0]
        c = (self.S @ q.reshape(n, -1).astype(np.float64)).reshape((self.S.shape[0],) + q.shape[1:])
        if box and grid is not None:
            p1, B, L, Na = c.shape
            base = np.clip(c[0], 0.0, None) + eps                                      # (B, L, N_all)
            rel = (c[1:] / base[None]).reshape(p1 - 1, B * L, Na)
            rel = smooth_params(rel, grid, box).reshape(p1 - 1, B, L, Na)
            c[1:] = rel * base[None]
        if cells is not None:
            c = c[..., cells]
        self.q = torch.from_numpy(c.astype(np.float32))
        self.q_eps = eps
        self.q_starts = SEASON_START if c.shape[1] == 4 else MONTH_START
        return self

    def qdm_ratio(self, pr, Pi, Py, strength, last4=False):
        """Multiplicative factor of each day (D, N): per season block, the ratio of the fitted quantile at
        state Pi + strength (Py - Pi) to the one at Pi, interpolated in the template value between the
        knots (constant beyond the ends); dry days stay dry."""
        q = self.q
        Pi, Py = self._p(Pi), self._p(Py)
        dpi = torch.as_tensor(np.asarray(Pi, np.float64) - self.P0, dtype=torch.float32, device=pr.device)
        dpt = torch.as_tensor(np.asarray(Pi, np.float64) + strength * (np.asarray(Py, np.float64) - np.asarray(Pi, np.float64))
                              - self.P0, dtype=torch.float32, device=pr.device)
        qs = torch.cummax(q[0] + torch.tensordot(dpi, q[1:], dims=1), dim=1).values      # (4, L, N), monotone knots
        qt = torch.cummax(q[0] + torch.tensordot(dpt, q[1:], dims=1), dim=1).values
        r = (qt.clamp(min=0) + self.q_eps) / (qs.clamp(min=0) + self.q_eps)              # (4, L, N)
        return self._block_interp(pr, qs, r, last4)

    def _block_interp(self, pr, qs, r, last4=False):
        """(D, N) factor of each day: per block, the ratio r (B, L, N) interpolated in the day's value between the
        knots qs (B, L, N) (constant beyond the ends). last4: pr is the four-day tail, last block only."""
        D = pr.shape[0]
        st = getattr(self, "q_starts", SEASON_START)                                     # block starts (4 seasons or 12 months)
        nb = len(st) - 1
        blocks = [nb - 1] if last4 else [b for b in range(nb)]
        out = torch.ones_like(pr)
        for b in blocks:
            d0, d1 = (0, D) if last4 else (int(st[b]), int(min(st[b + 1], D)))
            if d1 <= d0:
                continue
            x = pr[d0:d1].T.contiguous()                                                  # (N, d)
            k = qs[b].T.contiguous()                                                      # (N, L)
            rr = r[b].T.contiguous()
            L = k.shape[1]
            idx = torch.searchsorted(k, x)                                                # 0..L
            lo, hi = (idx - 1).clamp(0, L - 1), idx.clamp(0, L - 1)
            klo, khi = torch.gather(k, 1, lo), torch.gather(k, 1, hi)
            w = torch.where(khi > klo, (x - klo) / (khi - klo).clamp(min=1e-12), torch.zeros_like(x))
            rlo, rhi = torch.gather(rr, 1, lo), torch.gather(rr, 1, hi)
            out[d0:d1] = (rlo + w * (rhi - rlo)).T
        return out

    def donor_move(self, pr, Pi, dcol, last4=False):
        """Build v15 (A29): daily rain of donor cells moved to each cell's rain climate at the template's state Pi.
        pr (D, N) template rain of the cell set, dcol (N,) long: donor column of each cell. Per block, each day of
        the donor is multiplied by (q_c(Pi) + eps) / (q_d(Pi) + eps), interpolated between the donor's (monotone)
        knots in the donor's value, constant beyond the ends; dry days stay dry (the form of qdm_ratio with the two
        cells in the place of the two states). last4: pr is the four-day tail (last block). Returns (D, N)."""
        q = self.q
        dpi = torch.as_tensor(np.asarray(self._p(Pi), np.float64) - self.P0, dtype=torch.float32, device=pr.device)
        qs = torch.cummax(q[0] + torch.tensordot(dpi, q[1:], dims=1), dim=1).values      # (B, L, N), monotone knots
        qd = qs[..., dcol]
        x = pr[:, dcol]
        r = (qs.clamp(min=0) + self.q_eps) / (qd.clamp(min=0) + self.q_eps)
        return x * self._block_interp(x, qd, r, last4)


SEASON_START = np.array([0, 90, 181, 273, 365])          # JFM, AMJ, JAS, OND day ranges of a 365-day year
MONTH_START = np.concatenate([[0], np.cumsum([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])])   # build v13 (qmonth)
QLEVELS = (0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 0.98, 0.995)


def pr_quantiles(x_pr: torch.Tensor, levels=QLEVELS, month: bool = False) -> torch.Tensor:
    """(4, L, N) quantiles of daily pr (mm/day, all days) in the four season blocks of one year;
    month=True (build v13, qmonth): (12, L, N) in the twelve calendar months."""
    lv = torch.as_tensor(levels, dtype=torch.float32, device=x_pr.device)
    st = MONTH_START if month else SEASON_START
    return torch.stack([torch.quantile(x_pr[st[b]:st[b + 1]].float(), lv, dim=0) for b in range(len(st) - 1)])


def donor_table(q0, flat, nlat: int, nlon: int, lat, m: int, dmin: float, dmax: float, tol: float,
                ctl: bool = False, eps: float = 0.1, device="cpu") -> dict:
    """Build v15 (A29, plans/BUILD_v15_donor_rain.md): rain donors of each cell of a cell set, deterministic.
    q0 (B, L, N): fitted quantile intercepts (curves at the reference state); flat (N,): flat grid index
    (lat * nlon + lon) of the cells; lat (nlat,) degrees. Candidates: the other cells of the set at grid distance
    sqrt(drow^2 + (dcol cos(lat of the target row))^2) in [dmin, dmax] (columns wrap); ctl: the target's column is
    shifted by nlon // 2 before the distance is taken (control). Climate distance: RMS over blocks and knots of
    log((q_c + eps) / (q_d + eps)) (q clamped at 0). The m candidates with the smallest climate distance are kept,
    and of those the ones below tol. Returns dict(idx (m, N) long tensor, donor column of each slot, the cell itself
    where a slot is empty; valid (m, N) float tensor; n (N,) donors per cell; stats)."""
    q0 = np.asarray(q0, np.float64)
    flat = np.asarray(flat, np.int64)
    N = len(flat)
    lq = np.log(np.clip(q0, 0.0, None) + eps).reshape(-1, N).T                      # (N, B*L)
    row, col = flat // nlon, flat % nlon
    cosl = np.cos(np.deg2rad(np.asarray(lat, np.float64)))
    tcol = (col + nlon // 2) % nlon if ctl else col
    idx = np.tile(np.arange(N, dtype=np.int64), (m, 1))
    valid = np.zeros((m, N), bool)
    gd_used, cd_used = [], []
    cells_by_row = {r: np.flatnonzero(row == r) for r in np.unique(row)}
    for r in np.unique(row):
        tg = cells_by_row[r]                                                         # targets of this row
        rows_c = [rr for rr in cells_by_row if abs(rr - r) <= dmax]
        cand = np.concatenate([cells_by_row[rr] for rr in rows_c]) if rows_c else np.zeros(0, np.int64)
        if not len(cand):
            continue
        dr = (row[cand][None, :] - r).astype(np.float64)
        dc = np.abs(col[cand][None, :] - tcol[tg][:, None])
        dc = np.minimum(dc, nlon - dc).astype(np.float64)
        gd = np.sqrt(dr ** 2 + (dc * cosl[r]) ** 2)                                  # (n_tg, n_cand)
        ok = (gd >= dmin) & (gd <= dmax) & (cand[None, :] != tg[:, None])
        for a, c in enumerate(tg):
            cs = cand[ok[a]]
            if not len(cs):
                continue
            cd = np.sqrt(((lq[c][None, :] - lq[cs]) ** 2).mean(1))
            g = gd[a][ok[a]]
            o = np.lexsort((cs, g, cd))[:m]                                          # climate distance, then grid distance, then index
            o = o[cd[o] < tol]
            idx[:len(o), c] = cs[o]
            valid[:len(o), c] = True
            gd_used += list(g[o]); cd_used += list(cd[o])
    n = valid.sum(0)
    stats = dict(mean_donors=float(n.mean()), share_none=float((n == 0).mean()),
                 grid_dist=float(np.mean(gd_used)) if gd_used else float("nan"),
                 clim_dist=float(np.mean(cd_used)) if cd_used else float("nan"),
                 hist={int(k): int((n == k).sum()) for k in range(m + 1)})
    return dict(idx=torch.as_tensor(idx, device=device), valid=torch.as_tensor(valid.astype(np.float32), device=device),
                n=n, m=m, stats=stats)


def donor_log(d: dict, head: str = "") -> str:
    s = d["stats"]
    return (f"{head}donor table: m={d['m']}, mean donors per cell {s['mean_donors']:.3f}, share with none {s['share_none']:.3f}, "
            f"mean grid distance {s['grid_dist']:.3f}, mean climate distance {s['clim_dist']:.4f}, cells by count {s['hist']}")


def donor_diag(acc_own, acc_don, R: int, n: np.ndarray) -> dict:
    """Build v15 diagnostic (never used by the emulator): for the six rain indices, mean over cells with donors and
    target years of (mean over donor realizations) - (mean over own realizations), as a fraction of the own mean,
    and the difference split by the cells' donor counts. acc_own (Y, 6, N) sum over the R own members, acc_don
    (Y, 6, N) sum over the R x n donor members."""
    has = n > 0
    out = dict(diff=np.full(6, np.nan), frac=np.full(6, np.nan), by_count={})
    if not has.any():
        return out
    own = acc_own[:, :, has] / R
    don = acc_don[:, :, has] / (R * n[has])
    d = (don - own).mean((0, 2))
    out["diff"], out["frac"] = d, d / own.mean((0, 2))
    for k in np.unique(n[has]):
        s = n == k
        out["by_count"][int(k)] = (acc_don[:, :, s] / (R * k) - acc_own[:, :, s] / R).mean((0, 2))
    return out


def donor_diag_log(dg: dict, head: str = "") -> str:
    nm = F.COLS[9:]
    s = (f"{head}donor - own: " + " ".join(f"{c}={v:+.4f}" for c, v in zip(nm, dg["diff"]))
         + " | fraction " + " ".join(f"{c}={v:+.4f}" for c, v in zip(nm, dg["frac"])))
    for k, v in dg["by_count"].items():
        s += f" | n={k}: " + " ".join(f"{c}={x:+.4f}" for c, x in zip(nm, v))
    return s


def monthly_stats(get, n: int, with_tails: bool = False, progress=None, quant: dict | None = None):
    """Monthly mean (pr: log mean) and log daily spread (all days, days below the mean, days above) of
    each pool year; optionally the last four days of pr of each year (for 5-day sums across year
    boundaries). get(i) -> dict var -> (365, N) tensor. Arrays are preallocated (float32).
    quant: dict that receives the pr quantiles of every year: 'q' (season blocks) unless quant['season'] is
    False, and 'q12' (month blocks) if quant['month'] is True (build v13)."""
    seg = [np.flatnonzero(MONTH == m) for m in range(12)]
    mean, logsd, tails = {}, {}, []
    for i in range(n):
        x = get(i)
        if i == 0:
            N = x["tas"].shape[1]
            mean = {v: np.empty((n, 12, N), np.float32) for v in VARS}
            logsd = {k: np.empty((n, 12, N), np.float32) for v in TEMPS for k in (v, v + "_lo", v + "_hi")}
        for v in VARS:
            a = x[v]
            mm = torch.stack([a[s[0]:s[-1] + 1].mean(0) for s in seg])            # (12, N)
            if v == "pr":
                mean[v][i] = torch.log(mm.clamp(min=1e-3)).cpu().numpy()
                continue
            mean[v][i] = mm.cpu().numpy()
            sd, lo, hi = [], [], []
            for k, s in enumerate(seg):
                d = a[s[0]:s[-1] + 1]
                sd.append(d.std(0))
                dev = d - mm[k]
                neg = dev < 0
                lo.append(torch.sqrt((dev ** 2 * neg).sum(0) / neg.sum(0).clamp(min=1)))
                hi.append(torch.sqrt((dev ** 2 * ~neg).sum(0) / (~neg).sum(0).clamp(min=1)))
            for key, val in ((v, sd), (v + "_lo", lo), (v + "_hi", hi)):
                logsd[key][i] = torch.log(torch.stack(val).clamp(min=1e-2)).cpu().numpy()
        if with_tails:
            tails.append(x["pr"][-4:].clone())
        if quant is not None:                                                # seasonal pr quantiles for quantile-delta mapping
            for key, mo in (("q", False), ("q12", True)):
                if (quant.get("month", False) if mo else quant.get("season", True)):
                    qq = pr_quantiles(x["pr"], month=mo)
                    if i == 0:
                        quant[key] = np.empty((n,) + tuple(qq.shape), np.float32)
                    quant[key][i] = qq.cpu().numpy()
        if progress and (i + 1) % 50 == 0:
            progress(i + 1, n)
    return (mean, logsd, torch.stack(tails)) if with_tails else (mean, logsd)


# ----------------------------------------------------------------------------- members
def largest_remainder(w, n: int) -> np.ndarray:
    """Integer counts summing to n, proportional to the weights w (largest-remainder rounding)."""
    q = np.asarray(w, np.float64) / np.sum(w) * n
    c = np.floor(q).astype(int)
    r = n - c.sum()
    if r > 0:
        c[np.argsort(-(q - c), kind="stable")[:r]] += 1
    return c


def tilt_window(g_pool, cand, n_take, g0, near):
    """Build v17 (A39, plans/BUILD_v17_tilt_clip.md): of the candidate pool entries cand (list of indices, eligible,
    exclusions and same-year members already removed), sorted by level (stable on ties), the n_take consecutive ones
    whose mean level is closest to the target level g0. Ties (within 1e-12 K): the window that shares most entries with
    near (the plain nearest choice), then the lowest start. Returned in order of |level - g0| (stable), the order of
    the plain choice, so member r keeps the meaning 'r-th nearest' for the rain tails."""
    cand = np.asarray(cand, np.int64)
    if n_take <= 0:
        return []
    if len(cand) <= n_take:
        win = cand
    else:
        srt = cand[np.argsort(g_pool[cand], kind="stable")]
        cs = np.concatenate([[0.0], np.cumsum(g_pool[srt])])
        gap = np.abs((cs[n_take:] - cs[:-n_take]) / n_take - g0)                 # (len - n_take + 1,) windows
        best = np.flatnonzero(gap <= gap.min() + 1e-12)
        if len(best) > 1:
            ns = set(int(i) for i in near)
            ov = [sum(int(i) in ns for i in srt[s:s + n_take]) for s in best]
            best = best[np.argmax(ov)]                                           # first maximum = lowest start
        else:
            best = best[0]
        win = srt[best:best + n_take]
    return list(win[np.argsort(np.abs(g_pool[win] - g0), kind="stable")])


def nearest_picks(g_pool, g_tgt, K, same=None, same_frac=(), wscale=0.0, wcand=1.0, exclude=None,
                  x2_pool=None, x2_tgt=None, x2_scale=0.0, tilt=0):
    """(n_years, K) pool indices: the K nearest templates in warming level for each target year.
    tilt=1 (build v17, A39): instead of the K nearest, the K entries consecutive in level order whose mean level is
    closest to the target (tilt_window); same-year members are kept and the window is chosen for the other K - n;
    not combined with wscale or x2_scale (raises). 0 = off (present behaviour, bit-identical).
    x2_scale > 0 (build v9, template choice in two dimensions): distance = sqrt(dg^2 + (x2_scale * dx2)^2)
    with a second coordinate x2 (log sulphur) of the pool entries and target years; everything else
    (same-year share, exclusions, distance-weighted repeats on this distance) is unchanged. 0 = level only.
    same[j]: pool indices of calendar year j (0 = first target year) in the training SSPs; a share
    same_frac[j] of the members of target year j uses them (all runs branch from the same 2014 state,
    so the first years share weather; one fixed share per year, forum 757634).
    wscale > 0: distance-weighted repeats; the remaining members are spread over the round(wcand*n)
    nearest templates with counts proportional to exp(-|dg| / wscale) (largest remainder).
    exclude: pool indices that are never picked as nearest templates (duplicated same-year entries)."""
    if tilt not in (0, 1, 0.0, 1.0, False, True):
        raise ValueError(f"tilt={tilt}: only 0 and 1 are implemented")
    if tilt and (wscale or x2_scale):
        raise ValueError("tilt is not combined with wscale or x2_scale")
    g_pool, g_tgt = np.asarray(g_pool, np.float64), np.asarray(g_tgt, np.float64)
    dist = np.abs(g_pool[None, :] - g_tgt[:, None])
    if x2_scale:
        dx = x2_scale * (np.asarray(x2_pool, np.float64)[None, :] - np.asarray(x2_tgt, np.float64)[:, None])
        dist = np.sqrt(dist ** 2 + dx ** 2)
    if exclude is not None and len(exclude):
        dist[:, np.asarray(exclude)] = np.inf
    order = np.argsort(dist, axis=1, kind="stable")
    picks = order[:, :K].copy()
    for j in range(len(g_tgt)):
        f = same_frac[j] if j < len(same_frac) else 0.0
        n = int(round(f * K))
        sm = list(same[j]) if (n and same and j < len(same) and same[j]) else []
        n = n if sm else 0
        if not n and not wscale and not tilt:
            continue
        cand = [i for i in order[j] if i not in set(sm)] if sm else list(order[j])
        if tilt:                                                                 # build v17: balanced window, eligible entries only
            elig = [i for i in cand if np.isfinite(dist[j, i])]
            rest = tilt_window(g_pool, elig, K - n, g_tgt[j], elig[: K - n])
        elif wscale:
            nc = max(1, int(round(wcand * (K - n))))
            cand = np.array(cand[:nc])
            cnt = largest_remainder(np.exp(-dist[j, cand] / wscale), K - n)
            rest = list(np.repeat(cand, cnt))
        else:
            rest = cand[: K - n]
        picks[j] = np.array((sm * K)[:n] + rest)
    return picks


def _indices(X, th, tail, kind):
    """(15, B*N) with the columns of the requested kind filled (others zero)."""
    ref = X["pr"] if kind == "P" else X["tasmax"]
    out = torch.zeros((15, ref.shape[1]), dtype=torch.float32, device=ref.device)
    if kind in ("both", "T"):
        out[:9] = F.indices_temp(X["tasmax"], X["tasmin"], X["tas"], th)
    if kind in ("both", "P"):
        out[9:] = F.indices_pr(X["pr"], th, tail)
    return out


_MT: dict = {}


def _daily_corr(center, y):
    """Monthly pool-centring correction of target year y -> var -> (365, N) on its device (None if off)."""
    if center is None:
        return None
    out = {}
    for v, c in center.items():
        key = str(c.device)
        if key not in _MT:
            _MT[key] = torch.as_tensor(month_matrix(), dtype=torch.float32, device=c.device)
        out[v] = _MT[key] @ c[y]
    return out


_MON: dict = {}


def _src_shift(resp, srcfx, i):
    """Build v18 (A45): resp.src_shift if pool row i is flagged in srcfx ((n_rows,) bool or None), else None."""
    return resp.src_shift if (srcfx is not None and bool(srcfx[int(i)])) else None


def _pr_fac(center_pr, y, last4: bool = False):
    """Build v13 rain centring: (365, N) factor exp(-c) of the day's month of target year y (None if off);
    last4: the four-day tail (1, N), December's factor of year y."""
    if center_pr is None:
        return None
    if last4:
        return torch.exp(-center_pr[y, 11:12])
    key = str(center_pr.device)
    if key not in _MON:
        _MON[key] = torch.as_tensor(MONTH, dtype=torch.long, device=center_pr.device)
    return torch.exp(-center_pr[y][_MON[key]])


# ----------------------------------------------------------------------------- saturated cells (build v12, IDEAS A14)
# A rule on the daily temperatures (plans/BUILD_v12_saturated.md). For each cell, rates r of five daily statistics
# (mean per member and year) are taken from the emulator's own mapped realizations of the target scenario (first
# pass, every `stride`-th member column of picks); where r <= the side's limit the cell qualifies and, in the
# second pass, the offending days of every realization are set 0.01 K to the allowed side of the threshold.
# The decision uses daily statistics only, never an index. Operators are those of the official index code:
#   gsl: tas < 5 degC on days that lie in a within-year run of >= 6 such days (xclim GSL: season is tas >= thresh)
#   su : tasmax <= 25 degC (SU counts tasmax > 25)      tr: tasmin <= 20 degC (TR counts tasmin > 20)
#   fd : tasmin >= 0 degC  (FD counts tasmin < 0)       id: tasmax >= 0 degC  (ID counts tasmax < 0)
SAT_SIDES = ("gsl", "su", "tr", "fd", "id")
SAT_EPS = np.float32(0.01)
_UP = {k: float(np.float32(t) + SAT_EPS) for k, t in (("k5", F.K5), ("k20", F.K20), ("k25", F.K25))}   # just above
_DN0 = float(np.float32(F.K0) - SAT_EPS)                                                                # just below 0 degC


def sat_stats(X) -> torch.Tensor:
    """(5, M) day counts of the five statistics (SAT_SIDES order) of daily fields X var -> (D, M)."""
    tas, tx, tn = X["tas"], X["tasmax"], X["tasmin"]
    cold = tas < F.K5
    inrun = (F.run_back(cold) + F.run_fwd(cold) - 1) >= 6          # run length of each cold day
    return torch.stack([(cold & inrun).sum(0), (tx <= F.K25).sum(0), (tn <= F.K20).sum(0),
                        (tn >= F.K0).sum(0), (tx >= F.K0).sum(0)]).to(torch.float64)


def sat_rates(get, P_pool, P_tgt, picks, resp: "Response", last_days: int = 364, batch: int = 4, center=None,
              center_sd=None, srcfx=None, **opts) -> np.ndarray:
    """(5, N) mean per member and year of the five statistics over the members picks (Y, R') (a column subsample
    of the run's picks), from the same mapping as emulate_tm (temperatures only, pool centring included;
    center_sd: build v13 spread centring, as in emulate_tm)."""
    Y, R = picks.shape
    acc = None
    for i in np.unique(picks):
        x = get(int(i))
        ys = np.nonzero(picks == i)[0]
        for last in (False, True):
            yy = ys[(ys == Y - 1) == last]
            D = last_days if last else 365
            for b0 in range(0, len(yy), batch):
                yb = yy[b0:b0 + batch]
                parts = [resp.apply(x, P_pool[int(i)], P_tgt[int(y)], D, kind="T", corr=_daily_corr(center, int(y)),
                                    corr_sd=_daily_corr(center_sd, int(y)), shift=_src_shift(resp, srcfx, i), **opts)
                         for y in yb]
                X = {v: torch.cat([p[v] for p in parts], 1) for v in parts[0]}
                s = sat_stats(X).view(5, len(yb), -1).sum(1)
                acc = s if acc is None else acc + s
    return (acc / (Y * R)).cpu().numpy()


def sat_mask(rates: np.ndarray, limits: dict) -> np.ndarray:
    """(5, N) bool: cell qualifies on a side when its rate is at or below the side's limit (absent side: never)."""
    lim = np.array([limits.get(s, -1.0) for s in SAT_SIDES], np.float64)[:, None]
    return rates <= lim


def sat_edit(X: dict, mask: torch.Tensor, stats: dict | None = None) -> dict:
    """sat_edit_cols on the columns that have a day to edit on some qualifying side (a cheap superset test);
    all other columns are returned unchanged. Same result as editing every column, at a fraction of the cost."""
    tas, tx, tn = X["tas"], X["tasmax"], X["tasmin"]
    need = (((tas < F.K5).any(0) & mask[0]) | ((tx <= F.K25).any(0) & mask[1]) | ((tn <= F.K20).any(0) & mask[2])
            | ((tn >= F.K0).any(0) & mask[3]) | ((tx >= F.K0).any(0) & mask[4]))
    cols = torch.nonzero(need).flatten()
    if stats is not None:
        stats["cols"] = stats.get("cols", 0) + cols.numel()
        stats["cols_all"] = stats.get("cols_all", 0) + need.numel()
    if cols.numel() == 0:
        return X
    sub = sat_edit_cols({v: X[v][:, cols] for v in TEMPS}, mask[:, cols], stats)
    out = dict(X)
    for v in TEMPS:
        out[v] = X[v].index_copy(1, cols, sub[v])
    return out


def sat_edit_cols(X: dict, mask: torch.Tensor, stats: dict | None = None) -> dict:
    """Apply the saturated-cell edit to daily fields X var -> (D, M) on the cells mask (5, M) bool.
    Raising sides first (tr, su, gsl), then lowering (id, fd). A variable whose order with the edited one
    (tasmin <= tas <= tasmax) would break is moved by the same amount (at least to the edited value).
    GSL also sets the cold days among the first 6 days of the year (else a short cold spell on 1-6 January
    still shortens the season; build report). stats: optional dict of device counters (edited days per side,
    ordering violations on edited days, violations already present before the edit)."""
    tas, tx, tn = X["tas"], X["tasmax"], X["tasmin"]
    D = tas.shape[0]
    pre = ((tn > tas) | (tas > tx))
    edited = torch.zeros_like(tas, dtype=torch.bool)
    cnt, casc = [], []
    # tr: tasmin <= 20 degC -> 20.01; tas, then tasmax follow
    sel = (tn <= F.K20) & mask[2]
    new = torch.where(sel, _UP["k20"], tn); d = new - tn; tn = new
    mv = sel & (tas < tn); tas = torch.where(mv, torch.maximum(tas + d, tn), tas)
    mv2 = mv & (tx < tas); tx = torch.where(mv2, torch.maximum(tx + d, tas), tx)
    edited |= sel; cnt.append(sel.sum()); casc += [mv.sum(), mv2.sum()]
    # su: tasmax <= 25 degC -> 25.01 (raising tasmax keeps the order)
    sel = (tx <= F.K25) & mask[1]
    tx = torch.where(sel, _UP["k25"], tx)
    edited |= sel; cnt.append(sel.sum())
    # gsl: tas < 5 degC in a run of >= 6 days, or among the first 6 days -> 5.01; tasmax follows
    cold = tas < F.K5
    inrun = (F.run_back(cold) + F.run_fwd(cold) - 1) >= 6
    head = torch.zeros_like(cold); head[:6] = True
    sel = cold & (inrun | head) & mask[0]
    new = torch.where(sel, _UP["k5"], tas); d = new - tas; tas = new
    mv = sel & (tx < tas); tx = torch.where(mv, torch.maximum(tx + d, tas), tx)
    edited |= sel; cnt.append(sel.sum()); casc.append(mv.sum())
    # id: tasmax >= 0 degC -> -0.01; tas, then tasmin follow
    sel = (tx >= F.K0) & mask[4]
    new = torch.where(sel, _DN0, tx); d = tx - new; tx = new
    mv = sel & (tas > tx); tas = torch.where(mv, torch.minimum(tas - d, tx), tas)
    mv2 = mv & (tn > tas); tn = torch.where(mv2, torch.minimum(tn - d, tas), tn)
    edited |= sel; cnt.append(sel.sum()); casc += [mv.sum(), mv2.sum()]
    # fd: tasmin >= 0 degC -> -0.01 (lowering tasmin keeps the order)
    sel = (tn >= F.K0) & mask[3]
    tn = torch.where(sel, _DN0, tn)
    edited |= sel; cnt.append(sel.sum())
    if stats is not None:
        c = torch.stack([cnt[2], cnt[1], cnt[0], cnt[4], cnt[3]]).to(torch.float64)     # SAT_SIDES order
        bad = edited & ((tn > tas) | (tas > tx))
        cs = torch.stack(casc).to(torch.float64)          # followers moved: tr->tas, tr->tasmax, gsl->tasmax, id->tas, id->tasmin
        for k, v in (("days", c), ("casc", cs), ("bad", bad.sum().to(torch.float64)), ("pre", (pre & edited).sum().to(torch.float64))):
            stats[k] = v if k not in stats else stats[k] + v
    return dict(X, tas=tas, tasmax=tx, tasmin=tn)


def emulate(get, P_pool, P_tgt, picks, resp: Response, thr: dict, last_days: int = 364, batch: int = 8,
            progress=None, kind: str = "both", pr_clip: float = 0.7, center=None, center_sd=None, center_pr=None,
            donor=None, srcfx=None, **opts) -> np.ndarray:
    """Mean indices (n_years, 15, N) over the members given by picks (n_years, R), member by member.
    srcfx: build v18 (A45) (n_rows,) bool over the rows of P_pool, templates whose mapped temperatures get
    resp.src_shift subtracted (None = off).
    center: var -> (n_years, 12, N) pool-centring correction (Response.centring) or None.
    center_sd / center_pr: build v13 spread / rain centring (Response.centring_sd / centring_pr) or None.
    donor: build v15 (A29) donor table (donor_table) or None; rain indices only, each cell's rain indices are the
    mean over its R own and R x n_c donor realizations; the diagnostic is written to donor['diag']."""
    Y, R = picks.shape
    N = thr["tx90"].shape[1]
    acc = torch.zeros((Y, 15, N), dtype=torch.float64, device=thr["tx90"].device)
    dn = donor if (donor is not None and kind != "T") else None
    if dn is not None:
        acc_d = torch.zeros((Y, 6, N), dtype=torch.float64, device=thr["tx90"].device)
    for b0 in range(0, R, batch):
        rs = list(range(b0, min(b0 + batch, R)))
        B = len(rs)
        th = {k: v.repeat(1, B) for k, v in thr.items()}
        tail = None
        tails_d = [None] * (dn["m"] if dn is not None else 0)
        for yi in range(Y):
            D = last_days if yi == Y - 1 else 365
            cr = _daily_corr(center, yi) if kind != "P" else None
            csd = _daily_corr(center_sd, yi) if kind != "P" else None
            fpr = _pr_fac(center_pr, yi) if kind != "T" else None
            parts = [resp.apply(get(int(picks[yi, r])), P_pool[int(picks[yi, r])], P_tgt[yi], D, kind=kind,
                                pr_clip=pr_clip, corr=cr, corr_sd=csd, pr_fac=fpr,
                                shift=_src_shift(resp, srcfx, picks[yi, r]) if kind != "P" else None, **opts) for r in rs]
            X = {v: torch.cat([p[v] for p in parts], 1) for v in parts[0]}
            acc[yi] += _indices(X, th, tail, kind).view(15, B, N).sum(1).to(torch.float64)
            if kind != "T":
                tail = X["pr"][-4:]
            if dn is not None:                                  # build v15: donor realizations, one slot at a time
                for j in range(dn["m"]):
                    dc = dn["idx"][j]
                    pj = []
                    for r in rs:
                        pk = int(picks[yi, r])
                        xm = resp.donor_move(get(pk)["pr"], P_pool[pk], dc)
                        pj.append(resp.apply({"pr": xm}, P_pool[pk], P_tgt[yi], D, kind="P", pr_clip=pr_clip,
                                             pr_fac=fpr, **opts)["pr"])
                    Xp = torch.cat(pj, 1)
                    ij = F.indices_pr(Xp, th, tails_d[j]).view(6, B, N).sum(1).to(torch.float64)
                    acc_d[yi] += ij * dn["valid"][j].to(torch.float64)
                    tails_d[j] = Xp[-4:]
        if progress:
            progress(b0 + B, R)
    if dn is None:
        return (acc / R).cpu().numpy()
    return _donor_mean(acc, acc_d, R, dn)


def _donor_mean(acc, acc_d, R: int, dn: dict) -> np.ndarray:
    """Build v15: (Y, 15, N) means; rain indices over the R x (1 + n_c) realizations of each cell."""
    out = acc / R
    cnt = R * (1.0 + dn["valid"].to(torch.float64).sum(0))                      # (N,)
    out[:, 9:] = (acc[:, 9:] + acc_d) / cnt
    dn["diag"] = donor_diag(acc[:, 9:].cpu().numpy(), acc_d.cpu().numpy(), R, np.asarray(dn["n"]))
    return out.cpu().numpy()


def pool_tails(get, n: int) -> torch.Tensor:
    """(n, 4, N): the last four days of pr of every pool year (for 5-day sums that cross a year boundary)."""
    return torch.stack([get(i)["pr"][-4:] for i in range(n)])


def emulate_tm(get, tails, P_pool, P_tgt, picks, resp: Response, thr: dict, last_days: int = 364, batch: int = 4,
               progress=None, kind: str = "both", pr_clip: float = 0.7, center=None, sat=None, center_sd=None,
               center_pr=None, donor=None, srcfx=None, **opts) -> np.ndarray:
    """Same result as `emulate`, computed template by template: each template year is loaded once and
    mapped to every target year that uses it. Member r of year y is template picks[y, r]; its 5-day
    precipitation sums in early January use the member's previous year, picks[y-1, r], through `tails`.
    sat: None (off) or dict(mask=(5, N) bool tensor, stats=dict) for the saturated-cell edit (sat_edit).
    center_sd / center_pr: build v13 spread / rain centring (the tail of year y-1 gets December's rain
    factor of year y-1). donor: build v15 (A29) donor table (as in `emulate`). srcfx: build v18 (A45), as in `emulate`."""
    Y, R = picks.shape
    N = thr["tx90"].shape[1]
    dev = thr["tx90"].device
    acc = torch.zeros((Y, 15, N), dtype=torch.float64, device=dev)
    dn = donor if (donor is not None and kind != "T") else None
    if dn is not None:
        acc_d = torch.zeros((Y, 6, N), dtype=torch.float64, device=dev)
    used = np.unique(picks)
    for n_done, i in enumerate(used):
        x = get(int(i))
        sh = _src_shift(resp, srcfx, i) if kind != "P" else None
        ys, rs = np.nonzero(picks == i)
        groups = {"first": (ys == 0), "last": (ys == Y - 1), "mid": (ys > 0) & (ys < Y - 1)}
        for name, m in groups.items():
            yy, rr = ys[m], rs[m]
            D = last_days if name == "last" else 365
            for b0 in range(0, len(yy), batch):
                yb, rb = yy[b0:b0 + batch], rr[b0:b0 + batch]
                parts = [resp.apply(x, P_pool[int(i)], P_tgt[int(y)], D, kind=kind, pr_clip=pr_clip,
                                    corr=_daily_corr(center, int(y)) if kind != "P" else None,
                                    corr_sd=_daily_corr(center_sd, int(y)) if kind != "P" else None,
                                    pr_fac=_pr_fac(center_pr, int(y)) if kind != "T" else None, shift=sh, **opts) for y in yb]
                X = {v: torch.cat([p[v] for p in parts], 1) for v in parts[0]}
                if sat is not None and kind != "P":
                    X = sat_edit(X, sat["mask"].repeat(1, len(yb)), sat.get("stats"))
                tail = None
                if name != "first" and kind != "T":
                    tail = torch.cat([resp.apply_pr(tails[int(picks[y - 1, r])], P_pool[int(picks[y - 1, r])],
                                                    P_tgt[int(y) - 1], pr_clip, last4=True, qdm=opts.get("qdm", 0.0),
                                                    fac=_pr_fac(center_pr, int(y) - 1, last4=True))
                                      for y, r in zip(yb, rb)], 1)
                B = len(yb)
                th = {k: v.repeat(1, B) for k, v in thr.items()}
                idx = _indices(X, th, tail, kind).view(15, B, N)
                for b, y in enumerate(yb):
                    acc[int(y)] += idx[:, b].to(torch.float64)
                if dn is not None:                              # build v15: donor realizations, one slot at a time
                    for j in range(dn["m"]):
                        dc = dn["idx"][j]
                        xm = {"pr": resp.donor_move(x["pr"], P_pool[int(i)], dc)}
                        Xp = torch.cat([resp.apply(xm, P_pool[int(i)], P_tgt[int(y)], D, kind="P", pr_clip=pr_clip,
                                                   pr_fac=_pr_fac(center_pr, int(y)), **opts)["pr"] for y in yb], 1)
                        del xm
                        tj = None
                        if name != "first":
                            tj = torch.cat([resp.apply_pr(resp.donor_move(tails[int(picks[y - 1, r])], P_pool[int(picks[y - 1, r])],
                                                                          dc, last4=True),
                                                          P_pool[int(picks[y - 1, r])], P_tgt[int(y) - 1], pr_clip, last4=True,
                                                          qdm=opts.get("qdm", 0.0), fac=_pr_fac(center_pr, int(y) - 1, last4=True))
                                            for y, r in zip(yb, rb)], 1)
                        ij = F.indices_pr(Xp, th, tj).view(6, B, N)
                        w = dn["valid"][j].to(torch.float64)
                        for b, y in enumerate(yb):
                            acc_d[int(y)] += ij[:, b].to(torch.float64) * w
                        del Xp, tj, ij
        if progress:
            progress(n_done + 1, len(used))
    if dn is None:
        return (acc / R).cpu().numpy()
    return _donor_mean(acc, acc_d, R, dn)


def truth_indices(get_year, n_years: int, ndays, thr: dict) -> np.ndarray:
    """Indices of a real run: get_year(j) -> dict var -> (365, N); ndays[j] true day count."""
    out, tail = [], None
    for j in range(n_years):
        x = get_year(j)
        D = int(ndays[j])
        pr = (x["pr"][:D] / KG) * KG                       # as the official code sees a kg m-2 s-1 file
        idx = F.indices_year(x["tasmax"][:D], x["tasmin"][:D], x["tas"][:D], pr, thr, tail)
        out.append(idx.cpu().numpy())
        tail = pr[-4:]
    return np.stack(out)

