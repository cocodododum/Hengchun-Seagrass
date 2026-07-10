# mediation_core.py - shared mediation maths used by med_series.py and mediation.py.
# Indirect effect a*b, OLS paths, completely-standardized effect size (ab_cs) and its bootstrap CI, Kenny label.
import numpy as np

def indirect(Xa, Ma, Ya):
    """Vectorised indirect effect a*b along the last axis (a: M~X slope; b: coef on M in Y~X+M)."""
    n=Xa.shape[-1]; sX=Xa.sum(-1); sM=Ma.sum(-1); sY=Ya.sum(-1)
    Sxx=(Xa*Xa).sum(-1)-sX*sX/n; Smm=(Ma*Ma).sum(-1)-sM*sM/n
    Sxm=(Xa*Ma).sum(-1)-sX*sM/n; Sxy=(Xa*Ya).sum(-1)-sX*sY/n; Smy=(Ma*Ya).sum(-1)-sM*sY/n
    a=Sxm/Sxx; det=Sxx*Smm-Sxm*Sxm; b=(Sxx*Smy-Sxm*Sxy)/det
    return a*b

def ols(Xm, y):
    XtXi=np.linalg.inv(Xm.T@Xm); beta=XtXi@Xm.T@y; resid=y-Xm@beta
    n,k=Xm.shape; s2=(resid@resid)/(n-k); se=np.sqrt(np.diag(s2*XtXi)); return beta,se

def paths(Xv, Mv, Yv):
    """Raw and completely-standardized mediation paths (a,b,c,c', ab, ab_cs, PM)."""
    n=len(Xv)
    def cp(a,b): return (a*b).sum()-a.sum()*b.sum()/n
    Sxx=cp(Xv,Xv); Smm=cp(Mv,Mv); Syy=cp(Yv,Yv); Sxm=cp(Xv,Mv); Sxy=cp(Xv,Yv); Smy=cp(Mv,Yv)
    a=Sxm/Sxx; det=Sxx*Smm-Sxm*Sxm
    b=(Sxx*Smy-Sxm*Sxy)/det; cP=(Smm*Sxy-Sxm*Smy)/det; c=Sxy/Sxx
    sdx=np.sqrt(Sxx/(n-1)); sdm=np.sqrt(Smm/(n-1)); sdy=np.sqrt(Syy/(n-1)); ab=a*b
    return dict(a=a,b=b,c=c,cP=cP,ab=ab,a_std=a*sdx/sdm,b_std=b*sdm/sdy,
                c_std=c*sdx/sdy,cP_std=cP*sdx/sdy,ab_cs=ab*sdx/sdy,PM=ab/c if c!=0 else np.nan)

def boot_abcs(Xv, Mv, Yv, rng, B=5000):
    """Bootstrap 95% CI of the completely-standardized indirect effect ab_cs."""
    n=len(Xv); idx=rng.integers(0,n,size=(B,n)); Xb=Xv[idx]; Mb=Mv[idx]; Yb=Yv[idx]
    def cp(a,b): return (a*b).sum(-1)-a.sum(-1)*b.sum(-1)/n
    Sxx=cp(Xb,Xb); Smm=cp(Mb,Mb); Syy=cp(Yb,Yb); Sxm=cp(Xb,Mb); Sxy=cp(Xb,Yb); Smy=cp(Mb,Yb)
    a=Sxm/Sxx; det=Sxx*Smm-Sxm*Sxm; b=(Sxx*Smy-Sxm*Sxy)/det
    sdx=np.sqrt(Sxx/(n-1)); sdy=np.sqrt(Syy/(n-1)); v=a*b*sdx/sdy; v=v[np.isfinite(v)]
    return np.percentile(v,[2.5,97.5])

def kenny(x):
    x=abs(x); return "large" if x>=0.25 else "medium" if x>=0.09 else "small" if x>=0.01 else "very small"
