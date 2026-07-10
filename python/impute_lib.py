"""Seagrass imputation pipeline (faithful Python re-implementation of imputeTS na_seadec / na_kalman)."""
import numpy as np, pandas as pd

SHEETS = ['WN','DL','DH','NL','NH']
INDICATORS = ['cover(%)','leaf_prod(mg shoot-1 day-1)','AB(g100cm-2)',
              'shoot_AB(g)','DIP (μM)','DIN (μM)']
SEASON_ORDER = ['Winter','Spring','Summer','Autumn']   # Q1..Q4
ANOM_SUFFIX = '_anom'

def load_aggregate(path, sheet):
    """Read raw site sheet, aggregate to ONE value per (year, seasonⅠ) by averaging
    repeated samples, on a regular quarterly grid year_min..year_max x 4 seasons."""
    df = pd.read_excel(path, sheet_name=sheet)
    df = df[df['year'].notna()].copy()
    df['year'] = df['year'].astype(int)
    y0, y1 = df['year'].min(), df['year'].max()
    # regular grid
    grid = [(y, s) for y in range(y0, y1+1) for s in SEASON_ORDER]
    out = pd.DataFrame(grid, columns=['year','seasonⅠ'])
    for ind in INDICATORS:
        agg = (df.groupby(['year','seasonⅠ'])[ind]
                 .apply(lambda v: np.nanmean(v.values) if v.notna().any() else np.nan)
                 .reset_index())
        out = out.merge(agg, on=['year','seasonⅠ'], how='left')
    return out, (y0, y1)

def seasonal_means(values, season_idx):
    m = {}
    for s in range(4):
        vals = values[season_idx == s]
        vals = vals[~np.isnan(vals)]
        m[s] = vals.mean() if len(vals) else np.nan
    return np.array([m[s] for s in range(4)])

def _interp_with_ends(a):
    """Linear interpolation; leading/trailing NaNs filled by nearest (constant), == imputeTS rule=2."""
    a = a.astype(float).copy()
    idx = np.where(~np.isnan(a))[0]
    if len(idx) == 0:
        return a  # cannot impute
    full = np.interp(np.arange(len(a)), idx, a[idx])  # np.interp constant-extends ends
    return full

def na_seadec(x, season_idx):
    """Seasonal-decomposition imputation: remove seasonal means, linear-interpolate, add back."""
    x = x.astype(float)
    sm = seasonal_means(x, season_idx)
    deseason = x - sm[season_idx]
    filled = _interp_with_ends(deseason)
    return filled + sm[season_idx]

def na_kalman(x, season_idx, period=4):
    """Structural-model Kalman smoothing (analog of R imputeTS na_kalman + StructTS).
    Falls back to seadec if statsmodels unavailable or the fit fails."""
    x = x.astype(float)
    n = len(x)
    if np.isnan(x).all():
        return x
    try:
        from statsmodels.tsa.statespace.structural import UnobservedComponents
        import warnings; warnings.simplefilter('ignore')
        mod = UnobservedComponents(x, level='local linear trend',
                                   seasonal=period, stochastic_seasonal=True)
        res = mod.fit(disp=False, maxiter=200)
        # smoothed estimate of the observation (defined even where y is missing)
        est = np.asarray(res.smoother_results.smoothed_forecasts).ravel()
        out = x.copy()
        miss = np.isnan(x)
        out[miss] = est[miss]
        if np.isnan(out).any():            # safety net
            out = np.where(np.isnan(out), na_seadec(x, season_idx), out)
        return out
    except Exception as e:
        import os
        if os.environ.get('DEBUG_KALMAN'):
            import sys, traceback; print('KALMAN FALLBACK:', repr(e), file=sys.stderr); traceback.print_exc()
        return na_seadec(x, season_idx)

METHODS = {'na_seadec': na_seadec, 'na_kalman': na_kalman}

ANOM_NAMES = {
    'cover(%)': 'cover_anom',
    'leaf_prod(mg shoot-1 day-1)': 'leaf_prod_anom',
    'AB(g100cm-2)': 'AB_anom',
    'shoot_AB(g)': 'shoot_AB_anom',
    'DIP (μM)': 'DIP_anom',
    'DIN (μM)': 'DIN_anom',
}

def impute_series(x, season_idx, method_fn):
    """Impute ONLY internal gaps (within first..last observation). Leading/trailing
    NaN (outside the monitoring span) are left blank — we do not fabricate pre/post
    monitoring data. Returns (imputed_original, imputed_mask, seasonal_means)."""
    x = x.astype(float)
    sm = seasonal_means(x, season_idx)
    obs = np.where(~np.isnan(x))[0]
    out = x.copy()
    mask = np.zeros(len(x), dtype=bool)
    if len(obs) >= 2:
        f, l = obs[0], obs[-1]
        filled = method_fn(x, season_idx)
        internal = [i for i in range(f, l+1) if np.isnan(x[i])]
        for i in internal:
            out[i] = filled[i]; mask[i] = True
    return out, mask, sm

def process_sheet(path, sheet, method_fn):
    """Return (values_df, mask_df) with columns year, seasonⅠ, then per indicator
    the imputed original and its anomaly (= imputed value - seasonal mean)."""
    agg, span = load_aggregate(path, sheet)
    sidx = np.array([SEASON_ORDER.index(s) for s in agg['seasonⅠ']])
    cols = ['year', 'seasonⅠ']
    vals = {'year': agg['year'].values, 'seasonⅠ': agg['seasonⅠ'].values}
    masks = {'year': np.zeros(len(agg), bool), 'seasonⅠ': np.zeros(len(agg), bool)}
    for ind in INDICATORS:
        x = agg[ind].values.astype(float)
        imp, mask, sm = impute_series(x, sidx, method_fn)
        anom = imp - sm[sidx]                 # _anom = value - seasonal mean (definition preserved)
        aname = ANOM_NAMES[ind]
        vals[ind] = imp;        masks[ind] = mask
        vals[aname] = anom;     masks[aname] = mask     # same cells imputed
        cols += [ind, aname]
    return pd.DataFrame(vals)[cols], pd.DataFrame(masks)[cols], span

def cross_validate(path, frac=0.15, seed=42, reps=3):
    """Mask known values, impute, compare normalized RMSE for each method."""
    rng = np.random.default_rng(seed)
    errs = {m: [] for m in METHODS}
    for sheet in SHEETS:
        agg, _ = load_aggregate(path, sheet)
        sidx = np.array([SEASON_ORDER.index(s) for s in agg['seasonⅠ']])
        for ind in INDICATORS:
            x = agg[ind].values.astype(float)
            known = np.where(~np.isnan(x))[0]
            if len(known) < 12:
                continue
            sd = np.nanstd(x)
            if not np.isfinite(sd) or sd == 0:
                continue
            for _ in range(reps):
                k = max(1, int(len(known)*frac))
                mask = rng.choice(known, size=k, replace=False)
                xm = x.copy(); xm[mask] = np.nan
                # ensure each season still has >=1 value (seasonal means defined)
                ok = all(np.any(~np.isnan(xm[sidx==s])) for s in range(4))
                if not ok:
                    continue
                for mname, fn in METHODS.items():
                    pred = fn(xm, sidx)
                    e = (pred[mask] - x[mask]) / sd
                    errs[mname].append(np.sqrt(np.mean(e**2)))
    return {m: float(np.mean(v)) for m, v in errs.items() if v}, {m: len(v) for m,v in errs.items()}

if __name__ == '__main__':
    PATH = "seagrass_all_data.xlsx"
    agg, span = load_aggregate(PATH, 'site_raw_WN')
    print("WN grid:", agg.shape, "span", span)
    print(agg.head(6).to_string())
    sidx = np.array([SEASON_ORDER.index(s) for s in agg['seasonⅠ']])
    x = agg['AB(g100cm-2)'].values.astype(float)
    print("\nAB missing:", int(np.isnan(x).sum()), "/", len(x))
    print("seadec imputed (first 8):", np.round(na_seadec(x, sidx)[:8],3))
