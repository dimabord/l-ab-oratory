import numpy as np
from scipy import stats

CONV, MU, SIG = 0.10, 3.0, 1.5
ALPHA = 0.05

def draw(rng, n, conv_mult=1.0, spend_mult=1.0, whale_mult=1.0):
    k = rng.binomial(n, CONV*conv_mult)
    x = rng.lognormal(MU, SIG, k)
    if whale_mult != 1.0:
        thr = np.exp(MU + SIG*stats.norm.ppf(0.99))   # top 1% of buyers
        x = np.where(x > thr, x*whale_mult, x)
    return x*spend_mult          # only non-zero values; the rest are zeros

def welch(a, b, n):
    ma, mb = a.sum()/n, b.sum()/n
    va = ((a*a).sum() - n*ma*ma)/(n-1); vb = ((b*b).sum() - n*mb*mb)/(n-1)
    t = (mb-ma)/np.sqrt(va/n + vb/n)
    return 2*stats.norm.sf(abs(t)), mb-ma

def mwu(a, b, n):
    zeros = 2*n - len(a) - len(b)
    v = np.concatenate([a, b]); order = v.argsort()
    ranks = np.empty(len(v)); ranks[order] = zeros + np.arange(1, len(v)+1)
    rb = ranks[len(a):].sum() + (n-len(b))*(zeros+1)/2
    u = rb - n*(n+1)/2
    N = 2*n
    var = n*n/12*((N+1) - (float(zeros)**3-zeros)/(N*(N-1)))
    z = (u - n*n/2)/np.sqrt(var)
    return 2*stats.norm.sf(abs(z)), z

def winsor(a, b, n, q=0.99):
    zeros = 2*n - len(a) - len(b)
    v = np.concatenate([a, b])
    qn = max(0.0, (q*2*n - zeros)/len(v))
    cap = np.quantile(v, qn)
    return welch(np.minimum(a, cap), np.minimum(b, cap), n)

base = CONV*np.exp(MU+SIG**2/2)
share_top = stats.norm.cdf(SIG - stats.norm.ppf(0.99))
scen = {
 "A/A (no effect)": {},
 "all buyers spend +5%": dict(spend_mult=1.05),
 "conversion +5%": dict(conv_mult=1.05),
 "only top 1% spend more (+5% mean)": dict(whale_mult=1+0.05/share_top),
 "conversion +8%, spend -10%": dict(conv_mult=1.08, spend_mult=0.90),
}
SIMS = 4000
SIZES = (20_000, 100_000)
SEED = 42

def run_row(name, n, sims=SIMS, seed=SEED):
    """Simulate one scenario at one sample size and return its results line."""
    kw = scen[name]
    rng = np.random.default_rng(seed)
    res = {m: [] for m in ("welch","mwu","winsor")}
    for _ in range(sims):
        a, b = draw(rng, n), draw(rng, n, **kw)
        res["welch"].append(welch(a,b,n)); res["mwu"].append(mwu(a,b,n)); res["winsor"].append(winsor(a,b,n))
    true = kw.get("conv_mult",1)*kw.get("spend_mult",1)-1 if "whale_mult" not in kw else 0.05
    line = f"{name:36s} true {true:+.1%} |"
    for m, r in res.items():
        p, d = np.array(r).T
        sig = p < ALPHA
        line += f" {m}: sig {sig.mean():.1%} (up {(sig&(d>0)).mean():.1%}, down {(sig&(d<0)).mean():.1%})"
        if m != "mwu": line += f" est {d.mean()/base:+.2%}"
        line += " |"
    return line

if __name__ == "__main__":
    for n in SIZES:
        print(f"\n=== n per group = {n}, sims = {SIMS}, baseline ARPU = {base:.2f}")
        for name in scen:
            print(run_row(name, n), flush=True)
