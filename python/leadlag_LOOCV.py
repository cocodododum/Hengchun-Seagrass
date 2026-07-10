# ============================================================
# leadlag_LOOCV.py
# raw_master lead-lag Leave-One-Out cross-validation (LOOCV)
# Produces loocv.json / leadlag_loocv.csv used by Section E of the summary document
#
# data:T_NO_W_season.xlsxraw_mastersingle series(2001–2021)
# y = AB_anom(AB);x = each climate variable (leading AB by k seasons, k=0..4)
# Each climate(lead k)->AB pair is a simple regression AB ~ climate_{lead k}, leave-one-out.
# Simple-regression LOOCV has a closed form:
#   h_ii = 1/n + (x_i - x̄)^2 / Σ(x-x̄)^2
#   PRESS = Σ ( e_i / (1 - h_ii) )^2
#   Q² = 1 - PRESS/SST   (= cross-validated R2; >0 means out-of-sample skill)
#   R²(in-sample) = r²
# ============================================================
import numpy as np, pandas as pd, json

XLSX = "seagrass_all_data.xlsx"          # same folder as this file; use an absolute path if needed
SHEET = "climate_raw_master"
Y_COL = "AB_anom"                  # AB
PRED  = {"PMM":"PMM0", "Temp":"temp_anom0", "Rain":"rain_anom0",
         "Sal":"sal_anom0", "CP-ENSO":"CPENSO0"}
MAX_LEAD = 4                          # climate leads AB 0..4 season

def loocv_simple(x, y):
    """Leave-one-out CV (closed form) of the simple regression y~x. Returns n, r, R2, LOOCV-RMSE, Q2."""
    m = (~np.isnan(x)) & (~np.isnan(y))
    x, y = x[m], y[m]; n = len(x)
    if n < 10:
        return None
    xb, yb = x.mean(), y.mean()
    Sxx = ((x - xb) ** 2).sum()
    b1 = ((x - xb) * (y - yb)).sum() / Sxx
    b0 = yb - b1 * xb
    e = y - (b0 + b1 * x)                       # in-sample residual
    h = 1.0 / n + (x - xb) ** 2 / Sxx           # leverage (hat)
    press = float(((e / (1 - h)) ** 2).sum())   # PRESS
    SST = float(((y - yb) ** 2).sum())
    r = float(np.corrcoef(x, y)[0, 1])
    return dict(n=n, r=round(r, 3), R2=round(r * r, 3),
                rmse_cv=round(np.sqrt(press / n), 3), Q2=round(1 - press / SST, 3))

def main():
    df = pd.read_excel(XLSX, sheet_name=SHEET)
    AB = df[Y_COL].astype(float)
    rows, js = [], {}
    for name, col in PRED.items():
        x = df[col].astype(float)
        for lead in range(0, MAX_LEAD + 1):
            res = loocv_simple(x.shift(lead).values, AB.values)   # climate leads AB 'lead' season
            if res:
                rows.append([name, lead, res["n"], res["r"], res["R2"], res["rmse_cv"], res["Q2"]])
                js.setdefault(name, {})[lead] = {"r": res["r"], "q2": res["Q2"],
                                                 "r2": res["R2"], "n": res["n"]}
    R = pd.DataFrame(rows, columns=["predictor","lead","n","r","R2_insample","LOOCV_RMSE","Q2_CV"])
    R.to_csv("python/inputs/leadlag_loocv.csv", index=False)
    json.dump(js, open("python/inputs/loocv.json","w"), ensure_ascii=False, indent=0)
    print(R.to_string(index=False))
    print("\nsaved leadlag_loocv.csv, loocv.json")

if __name__ == "__main__":
    main()
