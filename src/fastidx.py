"""Fast re-implementation of the 15 leaderboard indices (torch; CPU or GPU).

Same definitions as external/ClimX/src/indices_xclim.py (xclim 0.59.1), checked against it by
research/check_fastidx.py. Used for validation runs and for the many-member builds; the organizers
recompute finalists with the official code from the daily fields (forum topic 748292), so every
build must also be reproducible through common.compute_indices.

Shapes: one year at a time, arrays (D, N) with D = 365 (364 for the last year of a run), N cells.
Temperatures in K, pr in mm/day. Thresholds (365, N) per day of year.
"""
from __future__ import annotations

import numpy as np
import torch

COLS = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL",
        "Rx5day", "CDD", "CWD", "R95p", "R10mm", "SDII"]
MID = 181            # index of 1 July in a noleap year
K25, K20, K0, K5 = np.float32(298.15), np.float32(293.15), np.float32(273.15), np.float32(278.15)


def run_back(mask: torch.Tensor) -> torch.Tensor:
    """Number of consecutive True values ending at each position (axis 0)."""
    c = torch.cumsum(mask.to(torch.int32), 0)
    reset = torch.cummax(torch.where(mask, torch.zeros_like(c), c), 0).values
    return c - reset


def run_fwd(mask: torch.Tensor) -> torch.Tensor:
    """Number of consecutive True values starting at each position (axis 0)."""
    return run_back(mask.flip(0)).flip(0)


def spell_days(mask: torch.Tensor, window: int) -> torch.Tensor:
    """Days in runs of at least `window` True values (xclim windowed_run_count)."""
    L = run_back(mask)
    nxt = torch.cat([mask[1:], torch.zeros_like(mask[:1])], 0)
    end = mask & ~nxt
    return torch.where(end & (L >= window), L, torch.zeros_like(L)).sum(0)


def growing_season(tas: torch.Tensor, window: int = 6) -> torch.Tensor:
    """xclim growing_season_length(thresh=5 degC, window=6, mid_date=07-01), one year."""
    D = tas.shape[0]
    cond = tas >= K5
    c1 = cond.clone()
    c1[MID + window - 1:] = False
    ok = run_fwd(c1) >= window
    has_beg = ok.any(0)
    beg = ok.to(torch.int32).argmax(0)
    t = torch.arange(D, device=tas.device)[:, None]
    nd = (~cond) & (t >= beg[None]) & (t >= MID)
    ok2 = run_fwd(nd) >= window
    has_end = ok2.any(0)
    end = ok2.to(torch.int32).argmax(0)
    length = torch.where(has_end, end - beg, D - beg)
    return torch.where(has_beg, length, torch.zeros_like(length))


def indices_temp(tx, tn, tm, thr):
    """The nine temperature indices of one year, (9, N) float32 in COLS[:9] order."""
    D = tx.shape[0]
    f = torch.float32
    return torch.stack([tx.max(0).values, tn.min(0).values,
                        (tx > K25).sum(0).to(f), (tn > K20).sum(0).to(f), (tn < K0).sum(0).to(f), (tx < K0).sum(0).to(f),
                        spell_days(tx > thr["tx90"][:D], 6).to(f), spell_days(tn < thr["tn10"][:D], 6).to(f),
                        growing_season(tm).to(f)], 0)


def indices_pr(pr, thr, pr_tail=None):
    """The six precipitation indices of one year, (6, N) float32 in COLS[9:] order. pr_tail: the last
    4 days of the previous year's pr (4, N) for the 5-day sums across the year boundary (None: first year)."""
    D = pr.shape[0]
    f = torch.float32
    p = pr if pr_tail is None else torch.cat([pr_tail, pr], 0)
    s5 = p[4:] + p[3:-1] + p[2:-2] + p[1:-3] + p[:-4]
    wet = pr >= 1.0
    cnt = wet.sum(0)
    wsum = torch.where(wet, pr, torch.zeros_like(pr)).sum(0)
    # xclim: CDD counts pr < 1, CWD counts pr > 1 (strict), SDII and R10mm use >=
    return torch.stack([s5.max(0).values, run_back(pr < 1.0).max(0).values.to(f), run_back(pr > 1.0).max(0).values.to(f),
                        torch.where(pr > thr["pr95"][:D], pr, torch.zeros_like(pr)).sum(0),
                        (pr >= 10.0).sum(0).to(f),
                        torch.where(cnt > 0, wsum / cnt.clamp(min=1), torch.zeros_like(wsum))], 0)


def indices_year(tx, tn, tm, pr, thr, pr_tail=None):
    """All 15 indices of one year, (15, N) float32 in COLS order. thr: dict tx90, tn10, pr95 -> (365, N)."""
    return torch.cat([indices_temp(tx, tn, tm, thr), indices_pr(pr, thr, pr_tail)], 0)


def percentile_doy(x: np.ndarray, per: float, window: int = 5) -> np.ndarray:
    """xclim.core.calendar.percentile_doy for a (n_years, 365, N) base period: per day of year, the
    percentile (alpha = beta = 1/3) of the values in a centred `window`-day window over all years; the
    window does not reach outside the base period (missing days are skipped, as in xclim)."""
    ny, D, N = x.shape
    flat = x.reshape(ny * D, N).astype(np.float64)
    h = window // 2
    pad = np.full((h, N), np.nan)
    fp = np.concatenate([pad, flat, pad], 0)
    out = np.empty((D, N), np.float64)                 # float64 as in xclim: comparisons with float32 data promote
    p = per / 100.0
    for d in range(D):
        idx = (np.arange(ny) * D + d)[:, None] + np.arange(window)[None, :]      # in padded coordinates
        v = np.sort(fp[idx.reshape(-1)], axis=0)                                   # NaN last
        n = np.isfinite(v).sum(0)
        vi = np.clip(n * p + (1 / 3 + p / 3) - 1, 0, n - 1)
        lo = np.floor(vi).astype(int)
        hi = np.minimum(lo + 1, n - 1)
        g = vi - lo
        cols = np.arange(N)
        out[d] = v[lo, cols] * (1 - g) + v[hi, cols] * g
    return out
