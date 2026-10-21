"""Chapter 28, advanced undergraduate tier: the statistics under the loss, the fit, and the score.

A longer lecture that follows the undergraduate pages and their deep file. It teaches what neither
the undergraduate lecture (cross-entropy as likelihood, perplexity, temperature, top-p, a scaling
law as a line, a reliability diagram, a paired standard error, teacher forcing) nor the postgraduate
lecture (the exponential family, Bradley-Terry, DPO, baselines, speculative decoding, conformal
filtering, watermarks) covers: what the loss measures (entropy, divergence, zero counts, bits per
character), training as gradient descent and what temperature does to entropy, scaling laws with a
floor and the compute split, calibration measured properly, and honest error bars on benchmarks.

Numbers (checked with numpy and scipy; the scene recomputes every one and the simulations are
seeded with kit.rng):

- Foundations: logits z = (2.0, 1.2, 0.6, -0.4) give softmax q = (0.5597, 0.2515, 0.1380,
  0.0508). Truth p = (0.50, 0.25, 0.15, 0.10). Costs -ln q = 0.580, 1.380, 1.980, 2.980; p x cost
  = 0.290, 0.345, 0.297, 0.298; cross-entropy H(p, q) = 1.230. Entropy H(p) = 1.208, so
  KL = 0.022.
- Entropy plus divergence, same p: close q (0.45, 0.30, 0.15, 0.10) cross-entropy 1.215, KL 0.007;
  skewed q (0.70, 0.10, 0.10, 0.10) 1.330, KL 0.122; uniform 1.386, KL 0.178. Entropy floors:
  almost forced (0.90, 0.05, 0.03, 0.02) 0.428; two equal words ln 2 = 0.693; p 1.208; four equal
  words ln 4 = 1.386.
- Zero probability: spread q (0.55, 0.30, 0.10, 0.05) has KL 0.037; q with zero on two words
  (0.6, 0.4, 0, 0) has infinite cross-entropy.
- Counting model: six words, P = (0.40, 0.25, 0.15, 0.10, 0.07, 0.03), 30 tokens, kit.rng(2801)
  gives counts 13, 9, 3, 3, 2, 0. Entropy of P is 1.519. P(some word has zero count) = 0.501
  exactly by inclusion-exclusion, 0.4997 in 10,000 simulated corpora (kit.rng(2802)). Add-a
  smoothing, expected held-out loss over 20,000 corpora (kit.rng(2803)): 1.690 at a = 0.01, minimum
  1.579 at the best a (between 1 and 2), 1.652 at a = 10.
- Bits: 1 nat = 1.443 bits. A 120-character sentence: tokeniser A 30 tokens at 2.0 nats (PPL
  7.39), B 24 tokens at 2.5 nats (PPL 12.18); both 60 nats, 0.5 nats per character, 0.721 bits.
- Gradient: z = (1.0, 0.5, 0, -0.5), q = (0.455, 0.276, 0.167, 0.102), observed word 2, gradient
  q - onehot = (0.455, -0.724, 0.167, 0.102), sum 0. Training run: observed frequencies
  f = (0.50, 0.30, 0.15, 0.05), step 0.5 from zero logits; loss 1.386 falls to H(f) = 1.142.
- Temperature entropy, z = (1.5, 1.0, 0.2, -0.5): 0.397, 0.813, 1.161, 1.320, 1.369 at tau = 0.25,
  0.5, 1, 2, 4; ceiling ln 4 = 1.386. At tau = 1, Var_q(z) = 0.360, and dH/dtau = 0.360 matches a
  central difference.
- Scaling floor: L = 1.7 + 400 N^-0.34, six sizes 1e7 to 1e9, 0.5% noise (kit.rng(2831)). Naive
  log-log slope 0.108; floor known 0.343 with SE 0.0023; at N = 1e11 naive 1.202, floor-aware
  1.771, truth 1.773. Refits of all three parameters over 1,000 noise draws (kit.rng(2832)): alpha
  central 95% range 0.30 to 0.38, E range 1.60 to 1.78, correlation 0.97.
- Compute split: exponents beta/(alpha + beta) = 0.28/0.62 = 0.452 and 0.548. With alpha and beta
  each moved by 0.03 either way the parameter exponent runs from 0.403 to 0.500.
- Calibration: confidence uniform on 0.5 to 1, correct with the stated probability, ten equal
  bins on 0.5 to 1. n = 200 (kit.rng(2844)) gives ECE 0.048. Over 3,000 perfect models of n = 200
  (kit.rng(2847)): mean 0.071, 5th to 95th percentile 0.044 to 0.101; n = 2000, 1,000 models: mean
  0.022. At n = 500, bins 5, 10, 20, 50: mean ECE 0.031, 0.044, 0.062, 0.098.
- Proper scores, belief p = 0.7: Brier minimum at q = 0.7 with value p(1 - p) = 0.21; log minimum at
  0.7; absolute error p + q(1 - 2p) minimum at q = 1, value 0.30.
- Temperature scaling (kit.rng(2842)): stated logits 2.5 times the truth, 2,000 validation points
  give tau-hat 2.67; on 5,000 test points log loss 0.644 to 0.512, ECE 0.128 to 0.013, accuracy
  0.742 unchanged.
- Paired variance: n = 400, p_A 0.55, p_B 0.60, both right 0.50. Cov 0.17, correlation 0.70,
  Var(D) = 0.2475 + 0.24 - 0.34 = 0.1475. SE paired 0.0192, unpaired 0.0349, gap 0.05; intervals
  -0.018 to 0.118 (unpaired) and 0.012 to 0.088 (paired). McNemar: b = 20, c = 40, (c - b)^2 /
  (b + c) = 6.67, root 2.58, p = 0.0098.
- Clustering: design effect 1 + (m - 1) rho = 2.2 for m = 5, rho = 0.3, SE inflation 1.48. 10,000
  simulated benchmarks of 100 passages x 5 (kit.rng(2851)), true accuracy 0.6, Beta passage
  effects: naive 95% interval covers 81.9%, passage-based 95.2%; mean SE 0.0219 against 0.0325.
- Repeated sampling: n = 400, Var(p_i) = 0.12, E[p_i(1 - p_i)] = 0.09. SE 0.0229 at K = 1, 0.0180 at
  K = 10, 0.0173 as K grows. Simulation (kit.rng(2852), 3,000 each): 0.0235, 0.0179, 0.0172 at K =
  1, 10, 100.
- Leaderboard: 20 variants, true accuracy 0.6, n = 300 (kit.rng(2853), 20,000 trials): best
  averages 0.652; 67.6% of trials have a best above 0.6 + 1.645 SE = 0.647.
- Worked audit (kit.rng(2873), 100 passages x 5; one illustrative draw, seed chosen for a clear story;
  over 2,000 other draws, kit.rng(2874), the gap averages about 0.02 and the passage-based SE exceeds the paired SE in
  95% of them): A 0.504, B 0.560, gap 0.056. SE unpaired 0.0315
  (z 1.78); paired 0.0222 (z 2.53); paired by passage 0.0254 (z 2.20); 95% interval 0.006 to 0.106.
"""

from itertools import combinations

from manim import *
from scipy import optimize, special, stats

import kit
from kit import theme as th

# Computed numbers -------------------------------------------------------------


def softmax(z, tau=1.0):
    return special.softmax(np.asarray(z, dtype=float) / tau)


def entropy(p):
    p = np.asarray(p, dtype=float)
    p = p[p > 0]
    return float(-(p * np.log(p)).sum())


def xent(p, q):
    return float(-(np.asarray(p) * np.log(np.asarray(q))).sum())


# Foundations: one context, four words.
WORDS = ["door", "window", "letter", "bottle"]
Z0 = np.array([2.0, 1.2, 0.6, -0.4])
P4 = np.array([0.50, 0.25, 0.15, 0.10])
Q0 = softmax(Z0)
COST0 = -np.log(Q0)
H4 = entropy(P4)
CE0 = xent(P4, Q0)

# Four models of the same context, for entropy plus divergence.
Q_CLOSE = np.array([0.45, 0.30, 0.15, 0.10])
Q_SKEW = np.array([0.70, 0.10, 0.10, 0.10])
Q_UNIF = np.full(4, 0.25)
Q_SPREAD = np.array([0.55, 0.30, 0.10, 0.05])
Q_ZERO = np.array([0.60, 0.40, 0.0, 0.0])
KL_SPREAD = xent(P4, Q_SPREAD) - H4
P_FORCED = np.array([0.90, 0.05, 0.03, 0.02])

# Counting model.
PV = np.array([0.40, 0.25, 0.15, 0.10, 0.07, 0.03])
NTOK = 30
H6 = entropy(PV)
COUNTS = kit.rng(2801).multinomial(NTOK, PV)
P_ZERO_EXACT = sum(
    (-1) ** (k + 1) * (1 - PV[list(S)].sum()) ** NTOK for k in range(1, 7) for S in combinations(range(6), k)
)
P_ZERO_SIM = float((kit.rng(2802).multinomial(NTOK, PV, size=10000) == 0).any(axis=1).mean())
_C = kit.rng(2803).multinomial(NTOK, PV, size=20000)
A_GRID = np.exp(np.linspace(np.log(0.01), np.log(10), 31))
SMOOTH = np.array([float(-(PV * np.log((_C + a) / (NTOK + 6 * a))).sum(axis=1).mean()) for a in A_GRID])
A_BEST = float(A_GRID[SMOOTH.argmin()])
SMOOTH_MIN = float(SMOOTH.min())

# Gradient of the softmax loss.
Z_G = np.array([1.0, 0.5, 0.0, -0.5])
Q_G = softmax(Z_G)
Y_G = 1
ONEHOT = np.eye(4)[Y_G]
GRAD = Q_G - ONEHOT
FREQ = np.array([0.50, 0.30, 0.15, 0.05])
HF = entropy(FREQ)
STEPS = 120
_z = np.zeros(4)
TRAJ_Q = []
TRAJ_L = []
for _ in range(STEPS + 1):
    _q = softmax(_z)
    TRAJ_Q.append(_q)
    TRAJ_L.append(xent(FREQ, _q))
    _z = _z - 0.5 * (_q - FREQ)
TRAJ_Q = np.array(TRAJ_Q)
TRAJ_L = np.array(TRAJ_L)

# Temperature and entropy.
Z_T = np.array([1.5, 1.0, 0.2, -0.5])


def h_of_tau(tau):
    return entropy(softmax(Z_T, tau))


_q1 = softmax(Z_T)
VAR_Z = float((_q1 * Z_T**2).sum() - (_q1 * Z_T).sum() ** 2)
DH_FD = (h_of_tau(1.001) - h_of_tau(0.999)) / 0.002

# Scaling law with a floor.
E_T, A_T, ALPHA_T = 1.7, 400.0, 0.34
N_RUNS = np.logspace(7, 9, 6)
TRUE_RUNS = E_T + A_T * N_RUNS**-ALPHA_T
LOSS_RUNS = TRUE_RUNS * np.exp(kit.rng(2831).normal(0, 0.005, 6))
LOGN = np.log10(N_RUNS)
SLOPE_N, ICPT_N = np.polyfit(np.log(N_RUNS), np.log(LOSS_RUNS), 1)
_X = np.column_stack([np.ones(6), np.log(N_RUNS)])
_y = np.log(LOSS_RUNS - E_T)
_b = np.linalg.lstsq(_X, _y, rcond=None)[0]
_res = _y - _X @ _b
SE_FLOOR = float(np.sqrt(_res @ _res / 4 * np.linalg.inv(_X.T @ _X)[1, 1]))
ALPHA_NAIVE = float(-SLOPE_N)
ALPHA_FLOOR = float(-_b[1])


def true_loss(n):
    return E_T + A_T * n**-ALPHA_T


def naive_loss(n):
    return float(np.exp(ICPT_N) * n**SLOPE_N)


def floor_loss(n):
    return float(E_T + np.exp(_b[0]) * n ** _b[1])


def _nl(n, e, la, a):
    return e + np.exp(la) * (n / 1e8) ** -a


_rr = kit.rng(2832)
_fits = []
for _ in range(1000):
    _l = TRUE_RUNS * np.exp(_rr.normal(0, 0.005, 6))
    try:
        _po, _ = optimize.curve_fit(_nl, N_RUNS, _l, p0=[1.0, np.log(0.4), 0.3], maxfev=20000)
        _fits.append((_po[0], _po[2]))
    except RuntimeError:
        pass
FITS = np.array(_fits)
FIT_CORR = float(np.corrcoef(FITS[:, 0], FITS[:, 1])[0, 1])
FIT_A_LO, FIT_A_HI = np.percentile(FITS[:, 1], [2.5, 97.5])
FIT_E_LO, FIT_E_HI = np.percentile(FITS[:, 0], [2.5, 97.5])

ALPHA_C, BETA_C = 0.34, 0.28
EXP_N = BETA_C / (ALPHA_C + BETA_C)
EXP_D = ALPHA_C / (ALPHA_C + BETA_C)
WOBBLE = [[(BETA_C + db) / (ALPHA_C + da + BETA_C + db) for db in (-0.03, 0, 0.03)] for da in (-0.03, 0, 0.03)]

# Calibration.
NBIN = 10


def ece_of(conf, y, m=NBIN):
    idx = np.minimum(((conf - 0.5) / 0.5 * m).astype(int), m - 1)
    err, pts = 0.0, []
    for k in range(m):
        sel = idx == k
        if sel.any():
            err += sel.sum() / len(conf) * abs(y[sel].mean() - conf[sel].mean())
            pts.append((float(conf[sel].mean()), float(y[sel].mean())))
    return float(err), pts


_r = kit.rng(2844)
_conf = _r.uniform(0.5, 1, 200)
ECE_DEMO, DEMO_PTS = ece_of(_conf, (_r.random(200) < _conf).astype(float))


def _sim_ece(rng, n, m, reps):
    out = np.empty(reps)
    for i in range(reps):
        conf = rng.uniform(0.5, 1, n)
        out[i] = ece_of(conf, (rng.random(n) < conf).astype(float), m)[0]
    return out


_r = kit.rng(2847)
ECE200 = _sim_ece(_r, 200, 10, 3000)
ECE2000 = _sim_ece(_r, 2000, 10, 1000)
BIN_COUNTS = [5, 10, 20, 50]
BIN_MEANS = [float(_sim_ece(_r, 500, m, 1500).mean()) for m in BIN_COUNTS]

P_BELIEF = 0.7

# Temperature scaling.
_r = kit.rng(2842)


def _gen(n):
    z = _r.normal(0, 1.6, n)
    y = (_r.random(n) < special.expit(z)).astype(float)
    return z * 2.5, y


_zv, _yv = _gen(2000)
_zt, _yt = _gen(5000)


def _nll(t, z, y):
    q = np.clip(special.expit(z / t), 1e-12, 1 - 1e-12)
    return float(-(y * np.log(q) + (1 - y) * np.log(1 - q)).mean())


TAU_HAT = float(optimize.minimize_scalar(lambda t: _nll(t, _zv, _yv), bounds=(0.2, 10), method="bounded").x)
NLL_BEFORE, NLL_AFTER = _nll(1.0, _zt, _yt), _nll(TAU_HAT, _zt, _yt)
ACC_TEMP = float(((_zt > 0) == (_yt == 1)).mean())


def _conf_of(z, t):
    q = special.expit(z / t)
    return np.maximum(q, 1 - q)


def _calib(z, t):
    conf = np.minimum(_conf_of(z, t), 0.999999)
    ok = ((z > 0) == (_yt == 1)).astype(float)
    return ece_of(conf, ok)


ECE_BEFORE, PTS_BEFORE = _calib(_zt, 1.0)
ECE_AFTER, PTS_AFTER = _calib(_zt, TAU_HAT)

# Paired comparison.
NP, PA, PB, PAB = 400, 0.55, 0.60, 0.50
COV_P = PAB - PA * PB
VA, VB = PA * (1 - PA), PB * (1 - PB)
VD = VA + VB - 2 * COV_P
CORR_P = COV_P / np.sqrt(VA * VB)
SE_UNP = float(np.sqrt((VA + VB) / NP))
SE_PAIR = float(np.sqrt(VD / NP))
GAP_P = PB - PA
B_ONLY_A = int(round(NP * (PA - PAB)))  # A right, B wrong
C_ONLY_B = int(round(NP * (PB - PAB)))  # B right, A wrong
BOTH_RIGHT = int(round(NP * PAB))
BOTH_WRONG = NP - BOTH_RIGHT - B_ONLY_A - C_ONLY_B
MCN = (C_ONLY_B - B_ONLY_A) ** 2 / (B_ONLY_A + C_ONLY_B)
MCN_P = float(stats.chi2.sf(MCN, 1))

# Clustering.
M_CL, RHO = 5, 0.3
DESIGN = 1 + (M_CL - 1) * RHO
_ba, _bb = 0.6 * (1 - RHO) / RHO, 0.4 * (1 - RHO) / RHO
_r = kit.rng(2851)
_G = 100
_pi = _r.beta(_ba, _bb, (10000, _G))
_y = _r.binomial(1, np.repeat(_pi, M_CL, axis=1)).reshape(10000, _G, M_CL)
_ph = _y.mean(axis=(1, 2))
_se_n = np.sqrt(_ph * (1 - _ph) / (_G * M_CL))
_se_c = _y.mean(axis=2).std(axis=1, ddof=1) / np.sqrt(_G)
Z_NAIVE = (_ph - 0.6) / _se_n
Z_CLUST = (_ph - 0.6) / _se_c
COV_NAIVE = float((np.abs(Z_NAIVE) < 1.96).mean())
COV_CLUST = float((np.abs(Z_CLUST) < 1.96).mean())
SE_NAIVE_MEAN, SE_CLUST_MEAN = float(_se_n.mean()), float(_se_c.mean())
_pi8 = kit.rng(2855).beta(_ba, _bb, 8)
GRID8 = kit.rng(2856).binomial(1, np.repeat(_pi8[:, None], M_CL, axis=1))

# Repeated sampling.
NQ, VAR_Q, MEAN_PQ = 400, 0.12, 0.09


def se_rep(k):
    return float(np.sqrt((VAR_Q + MEAN_PQ / k) / NQ))


_r = kit.rng(2852)
_a_, _b_ = 0.225, 0.525  # Beta with mean 0.3 and variance 0.12
K_LIST = [1, 2, 5, 10, 100]
SE_SIM = []
for _k in K_LIST:
    _est = [_r.binomial(_k, _r.beta(_a_, _b_, NQ)).sum() / (_k * NQ) for _ in range(3000)]
    SE_SIM.append(float(np.std(_est)))

# Leaderboard.
NV, NLB, P_LB = 20, 300, 0.6
_best = (kit.rng(2853).binomial(NLB, P_LB, (20000, NV)) / NLB).max(axis=1)
SE_LB = float(np.sqrt(P_LB * (1 - P_LB) / NLB))
THRESH_LB = P_LB + 1.645 * SE_LB
FRAC_LB = float((_best > THRESH_LB).mean())
BEST_MEAN = float(_best.mean())

# Worked audit: 100 passages of 5 questions, two models.
G_W, M_W = 100, 5
_r = kit.rng(2873)
_u = np.repeat(_r.normal(0, 1.6, G_W), M_W)
_v = _r.normal(0, 2.0, G_W * M_W)
_d = _u + _v
_w = np.repeat(_r.normal(0, 1.0, G_W), M_W)
ANS_A = (_r.random(G_W * M_W) < special.expit(0.3 - _d)).astype(int)
ANS_B = (_r.random(G_W * M_W) < special.expit(0.5 + _w - _d)).astype(int)
DIFF = ANS_B - ANS_A
NW = G_W * M_W
ACC_A, ACC_B = float(ANS_A.mean()), float(ANS_B.mean())
GAP_W = float(DIFF.mean())
SE_W_UNP = float(np.sqrt(ACC_A * (1 - ACC_A) / NW + ACC_B * (1 - ACC_B) / NW))
SE_W_PAIR = float(DIFF.std(ddof=1) / np.sqrt(NW))
SE_W_CLUS = float(DIFF.reshape(G_W, M_W).mean(axis=1).std(ddof=1) / np.sqrt(G_W))

# How typical is that audit? Repeat the same generator 2,000 times with fresh draws.
_r = kit.rng(2874)
_gaps, _sp, _sc = [], [], []
for _ in range(2000):
    _u2 = np.repeat(_r.normal(0, 1.6, G_W), M_W)
    _v2 = _r.normal(0, 2.0, G_W * M_W)
    _w2 = np.repeat(_r.normal(0, 1.0, G_W), M_W)
    _a2 = (_r.random(G_W * M_W) < special.expit(0.3 - _u2 - _v2)).astype(int)
    _b2 = (_r.random(G_W * M_W) < special.expit(0.5 + _w2 - _u2 - _v2)).astype(int)
    _d2 = _b2 - _a2
    _gaps.append(_d2.mean())
    _sp.append(_d2.std(ddof=1) / np.sqrt(G_W * M_W))
    _sc.append(_d2.reshape(G_W, M_W).mean(axis=1).std(ddof=1) / np.sqrt(G_W))
AUDIT_MEAN_GAP = float(np.mean(_gaps))
AUDIT_CLUS_UP = float((np.array(_sc) > np.array(_sp)).mean())


def f2(x):
    return f"{x:.2f}"


def f3(x):
    return f"{x:.3f}"


def pct(x):
    return f"{100 * x:.0f}"


# Drawing helpers --------------------------------------------------------------


def word_bars(vals, words, ymax=1.0, width=4.6, height=2.4, colors=None, fmt="{:.2f}", signed=False,
              show_values=True):
    """Bars for a short vector, baseline at y = 0; `signed` draws up and down from the baseline."""
    n = len(vals)
    slot = width / n
    bw = slot * 0.6
    unit = height / ymax
    base = Line([-width / 2, 0, 0], [width / 2, 0, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
    rects, vals_l, words_l = VGroup(), VGroup(), VGroup()
    low = -height if signed else 0.0
    for i, v in enumerate(vals):
        x = -width / 2 + slot * (i + 0.5)
        col = colors[i] if isinstance(colors, (list, tuple)) else (colors or th.ACCENT)
        h = abs(v) * unit
        r = Rectangle(width=bw, height=max(h, 0.02), fill_color=col, fill_opacity=0.8, stroke_width=0)
        r.move_to([x, h / 2 if v >= 0 else -h / 2, 0])
        rects.add(r)
        if show_values:
            lab = kit.label(fmt.format(v), size=th.SIZE_LABEL, color=th.INK_3)
            if v >= 0:
                lab.next_to(r, UP, buff=0.08)
            else:
                lab.next_to(r, DOWN, buff=0.08)
            vals_l.add(lab)
        w = kit.label(words[i], size=th.SIZE_LABEL, color=th.INK_2)
        w.move_to([x, low - 0.32 - (0.1 if signed else 0.0), 0])
        words_l.add(w)
    g = VGroup(base, rects, vals_l, words_l)
    g.base, g.rects, g.vals, g.words = base, rects, vals_l, words_l
    return g


def note(tex, width=5.0, color=th.INK_2, size=th.SIZE_SMALL):
    return kit.prose(tex, size=size, color=color, width=width)


def fm(tex, size=th.SIZE_MATH_SMALL):
    return kit.formula(tex, size=size)


def ticks_x(ax, pairs, y=None, size=th.SIZE_LABEL - 2):
    """Custom x tick labels: pairs of (value, text)."""
    y = ax.y_range[0] if y is None else y
    out = VGroup()
    for v, text in pairs:
        lab = kit.math_label(text, size=size, color=th.INK_3)
        lab.next_to(ax.c2p(v, y), DOWN, buff=0.16)
        out.add(lab)
    return out


def ticks_y(ax, pairs, x=None, size=th.SIZE_LABEL - 2):
    x = ax.x_range[0] if x is None else x
    out = VGroup()
    for v, text in pairs:
        lab = kit.math_label(text, size=size, color=th.INK_3)
        lab.next_to(ax.c2p(x, v), LEFT, buff=0.14)
        out.add(lab)
    return out


def smooth_line(ax, xs, ys, color, stroke=th.STROKE_CURVE):
    m = VMobject(color=color, stroke_width=stroke)
    m.set_points_smoothly([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return m


def polyline(ax, xs, ys, color, stroke=th.STROKE_CURVE):
    m = VMobject(color=color, stroke_width=stroke)
    m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return m


def hline(ax, y, color=th.INK_4, x0=None, x1=None):
    x0 = ax.x_range[0] if x0 is None else x0
    x1 = ax.x_range[1] if x1 is None else x1
    return DashedLine(ax.c2p(x0, y), ax.c2p(x1, y), color=color, stroke_width=th.STROKE_AXIS)


def dots_at(ax, xs, ys, color, radius=0.08):
    return VGroup(*[Dot(ax.c2p(x, y), radius=radius, color=color) for x, y in zip(xs, ys)])


def grouped_bars(series, words, ymax=1.0, ymin=0.0, width=9.0, height=3.2, colors=None, show=None, fmt="{:.2f}"):
    """Several bar series side by side for each word; the baseline is at y = 0."""
    n, k = len(words), len(series)
    slot = width / n
    bw = slot * 0.8 / k
    unit = height / (ymax - ymin)
    base = Line([-width / 2, 0, 0], [width / 2, 0, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
    rects, vals = [], []
    for j, s in enumerate(series):
        rj, vj = VGroup(), VGroup()
        for i, v in enumerate(s):
            x = -width / 2 + slot * (i + 0.5) + (j - (k - 1) / 2) * bw
            h = abs(v) * unit
            r = Rectangle(width=bw * 0.92, height=max(h, 0.02), fill_color=colors[j], fill_opacity=0.8, stroke_width=0)
            r.move_to([x, h / 2 if v >= 0 else -h / 2, 0])
            rj.add(r)
            if show is None or show[j]:
                lab = kit.label(fmt.format(v), size=th.SIZE_LABEL, color=th.INK_3)
                lab.next_to(r, UP if v >= 0 else DOWN, buff=0.06)
                vj.add(lab)
        rects.append(rj)
        vals.append(vj)
    words_l = VGroup(*[kit.label(w, size=th.SIZE_LABEL, color=th.INK_2).move_to(
        [-width / 2 + slot * (i + 0.5), ymin * unit - 0.35, 0]) for i, w in enumerate(words)])
    g = VGroup(base, *rects, *vals, words_l)
    g.base, g.rects, g.vals, g.words = base, rects, vals, words_l
    return g


# The lecture ------------------------------------------------------------------


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Statistics inside language models, in depth. "
                "This long lecture takes the chapter's ideas apart, one at a time. "
                "It asks where all of this hides inside a model that predicts the next token."
            )
        )
        self.recap()
        self.f_softmax()
        self.f_average()
        self.plan()
        # What the loss measures.
        self.split()
        self.floor()
        self.gibbs()
        self.direction()
        self.zero_counts()
        self.smoothing()
        self.bits()
        # Training as gradient descent.
        self.gradient()
        self.gradient_bars()
        self.training_run()
        self.moment_match()
        self.entropy_temp()
        self.entropy_derive()
        # Scaling laws with a floor.
        self.floor_curve()
        self.six_runs()
        self.naive_line()
        self.floor_removed()
        self.extrapolate()
        self.floor_unknown()
        self.compute_optimal()
        self.ratio_wobble()
        # Calibration done properly.
        self.ece_diagram()
        self.ece_noise()
        self.ece_bins()
        self.proper_curves()
        self.brier_derive()
        self.temp_scaling()
        # Honest error bars.
        self.paired_intervals()
        self.mcnemar()
        self.clusters()
        self.cluster_sim()
        self.repeated_formula()
        self.repeated_sim()
        self.leaderboard()
        # Worked audit.
        self.audit_claim()
        self.audit_ses()
        self.audit_verdict()
        self.closing_slide(
            [
                r"Loss $=$ entropy $+$ divergence: a floor, and an infinite cost for zero.",
                r"The gradient is predicted minus observed; temperature raises entropy.",
                r"Fit scaling laws with a floor, and quote the ridge, not one standard error.",
                r"Calibration error has a noise floor; proper scores keep forecasters honest.",
                r"Error bars: pair, cluster, resample, and never report the best of many.",
            ],
            narration=(
                "Here is what to keep. "
                "The loss is the entropy of the text plus a divergence, so it has a floor, and a model that gives a "
                "word zero probability pays an infinite price. "
                "The gradient of the softmax loss is predicted minus observed, and raising the temperature always "
                "raises the entropy. "
                "A scaling law needs a floor, and its honest uncertainty lives in the trade-off between the floor "
                "and the exponent. "
                "Calibration error has a noise floor of its own, proper scores keep a forecaster honest, and one "
                "temperature repairs overconfidence. "
                "A benchmark error bar should pair the models, respect the clusters, count the repeated samples, "
                "and never come from the best of many tries. "
                "The next chapter asks what a model that fits people's data this well reveals about any one "
                "person in it."
            ),
            stepping_up=(
                "The postgraduate lecture treats the softmax as an exponential family, derives preference "
                "learning, and proves why speculative decoding is exact."
            ),
            book_section="s-stepping-up",
        )

    # Opening ------------------------------------------------------------------

    def recap(self):
        self.slide("recap", "Where this lecture sits", book_section="s-what-you-already-know")

        def card(head, color, body, filled=False):
            h = kit.label(head, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            b = kit.prose(body, size=th.SIZE_LABEL, color=th.INK_2, width=5.4)
            col = VGroup(h, b).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
            panel = RoundedRectangle(width=6.1, height=col.height + 0.7, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.10 if filled else 0.05), fill_opacity=1,
                                     stroke_color=color if filled else th.RULE, stroke_width=2.5 if filled else 1.5)
            col.move_to(panel).align_to(panel, LEFT).shift(RIGHT * 0.35)
            return VGroup(panel, col)

        ug = card("Undergraduate lecture", th.tier_color("undergrad"),
                  r"Training is maximum likelihood; perplexity; temperature and top-$p$; a scaling law as a "
                  r"line on log axes; a reliability diagram; a paired standard error; teacher forcing.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"The softmax as an exponential family; Bradley-Terry and DPO; baselines; speculative "
                  r"decoding; conformal filtering; watermark tests.")
        tallest = max(ug[0].height, pg[0].height)
        for c in (ug, pg):
            c[0].stretch_to_fit_height(tallest)
        row = VGroup(ug, pg).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        line = kit.prose(
            r"\textbf{This lecture goes further.} If the basics are unfamiliar, watch these undergraduate slides "
            r"first: ``Cross-entropy is a negative log-likelihood'', ``A scaling law is a straight line on log "
            r"axes'', ``Calibration'', and ``Compare two models question by question''.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2)
        col = VGroup(row, line).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture shows that training is maximum likelihood, that temperature and top-p "
            "reshape the draw, that a scaling law is a straight line on log axes, and that a benchmark score is an "
            "estimate. "
            "The postgraduate lecture names the exponential family behind the softmax, derives preference learning "
            "from Bradley-Terry, and proves that speculative decoding is exact. "
            "This lecture goes further. "
            "It goes into what the loss measures, how training follows its gradient, why a scaling fit needs a "
            "floor, how to measure calibration, and how to put an honest error bar on a benchmark. "
            "If the basics are unfamiliar, watch the undergraduate slides on cross-entropy, scaling laws, "
            "calibration, and paired scores first, then come back."
        ) as t:
            t.wait_until("The undergraduate lecture")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture goes")
            self.play(FadeIn(line), run_time=0.8)

    def f_softmax(self):
        self.slide("softmax-recap", "A prediction is a list of probabilities",
                   book_section="s-reshaping-the-distribution-before-drawing-from-it")
        ctx = kit.prose(r"\textit{She opened the \dots}", size=th.SIZE_BODY, color=th.INK_2, width=None)
        bars = word_bars(Q0, WORDS, ymax=0.6, width=6.4, height=2.6, colors=self.color)
        f = fm(r"q_w = \frac{e^{z_w}}{\sum_v e^{z_v}}")
        zs = VGroup(*[kit.math_label(f"{z:.1f}", size=th.SIZE_LABEL, color=th.ORANGE) for z in Z0])
        for z, w in zip(zs, bars.words):
            z.next_to(w, DOWN, buff=0.2)
        zl = kit.label("logit", size=th.SIZE_LABEL, color=th.ORANGE).next_to(zs[0], LEFT, buff=0.3)
        zs.add(zl)
        left = VGroup(ctx, VGroup(bars, zs)).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        right = VGroup(f, kit.prose(r"The four numbers add to $1$.", size=th.SIZE_SMALL, width=4.5)).arrange(
            DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(left, right).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Every model in this lecture does one thing. "
            "Given some text, it gives each word in its vocabulary a score, called a logit. "
            "Say the text is: she opened the. "
            "Four words get the logits 2.0, 1.2, 0.6, and minus 0.4. "
            "The softmax turns scores into probabilities: raise e to each score, then divide by the total. "
            "Door gets 0.56, window 0.25, letter 0.14, and bottle 0.05. "
            "These four numbers add to one, and they are the model's whole answer. "
            "The undergraduate lecture shows how temperature reshapes them."
        ) as t:
            self.play(FadeIn(ctx), FadeIn(bars.base), FadeIn(bars.words), run_time=0.8)
            t.wait_until("Four words get")
            self.play(FadeIn(zs), run_time=0.8)
            t.wait_until("The softmax turns")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Door gets")
            self.play(LaggedStart(*[GrowFromEdge(r, DOWN) for r in bars.rects], lag_ratio=0.2), FadeIn(bars.vals),
                      run_time=1.6)
            t.wait_until("These four numbers")
            self.play(FadeIn(right[1]), run_time=0.6)

    def f_average(self):
        self.slide("average-surprise", "Average surprise is the cross-entropy",
                   book_section="s-training-as-maximum-likelihood")
        rows = [[w, f"${p:.2f}$", f"${q:.2f}$", f"${c:.2f}$", f"${p * c:.2f}$"]
                for w, p, q, c in zip(WORDS, P4, Q0, COST0)]
        rows.append(["", "", "", "total", rf"$\mathbf{{{CE0:.2f}}}$"])
        tab = kit.table(rows, header=["word", "$p$ (real)", "$q$ (model)", r"$-\ln q$", r"$p\times(-\ln q)$"],
                        align=["l", "r", "r", "r", "r"], size=th.SIZE_SMALL)
        f = fm(r"H(p, q) = -\sum_w p(w)\ln q(w) = 1.23")
        col = VGroup(tab, f).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Suppose real writers, in that same context, choose door half the time, window a quarter, letter 0.15, "
            "and bottle 0.10. "
            "Call that the true distribution, p. "
            "When the real word is door, the model pays minus the log of 0.56, which is 0.58 nats. "
            "Weight each cost by how often that word really occurs, and add. "
            "The total is 1.23 nats. "
            "That is the cross-entropy of the model against the truth. "
            "Training pushes it down, averaged over a whole corpus."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("Call that the true")
            self.play(*[FadeIn(VGroup(*tab.cells[i][:3])) for i in range(1, 5)], run_time=1.0)
            t.wait_until("When the real word")
            self.play(*[FadeIn(tab.cells[i][3]) for i in range(1, 5)], run_time=0.9)
            t.wait_until("Weight each cost")
            self.play(*[FadeIn(tab.cells[i][4]) for i in range(1, 5)], run_time=0.9)
            t.wait_until("The total is")
            self.play(FadeIn(VGroup(*tab.cells[5])), run_time=0.7)
            t.wait_until("That is the cross")
            self.play(Write(f), run_time=1.2)

    def plan(self):
        self.slide("plan", "Five themes", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"What does the loss really measure? Entropy, divergence, and zero probability.",
                r"Training as gradient descent, and what temperature does to entropy.",
                r"Scaling laws with a floor, and how to split a compute budget.",
                r"Calibration done properly: noise, proper scores, one-parameter repair.",
                r"Honest error bars: pairing, clusters, repeated samples, leaderboards.",
            ],
            size=th.SIZE_BODY, width=12.0, marker_color=self.color)
        foot = kit.prose(r"\textit{A worked audit of one claim ties them together.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Five themes organise the rest of the lecture. "
            "First, what the loss really measures: entropy, divergence, and what happens when a word gets zero "
            "probability. "
            "Second, training as gradient descent: the gradient of the softmax loss, and what temperature does to "
            "entropy. "
            "Third, scaling laws: why the straight-line fit needs a floor, and how a compute budget is best split. "
            "Fourth, calibration done properly: the noise in the usual measure, proper scoring rules, and a "
            "one-parameter repair. "
            "Fifth, benchmarks: how pairing, clusters, repeated sampling, and leaderboards change an error bar. "
            "A worked audit at the end ties them together."
        ) as t:
            for row, frag in zip(rows, ["First, what", "Second, training", "Third, scaling", "Fourth, calibration",
                                        "Fifth, benchmarks"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked audit")
            self.play(FadeIn(foot), run_time=0.6)

    # What the loss measures ---------------------------------------------------

    def split(self):
        self.slide("split", "Cross-entropy is entropy plus divergence",
                   book_section="s-cross-entropy-entropy-and-kl-divergence")
        f = fm(r"H(p, q) \;=\; \underbrace{H(p)}_{\text{truth}} \;+\; \underbrace{\mathrm{KL}(p\,\Vert\,q)}_{\text{extra cost}}")
        models = [("the truth", P4), ("close", Q_CLOSE), ("favours door", Q_SKEW), ("uniform guess", Q_UNIF)]
        rows = [[n, f"${xent(P4, q):.3f}$", f"${H4:.3f}$", f"${xent(P4, q) - H4:.3f}$"] for n, q in models]
        tab = kit.table(rows, header=["model $q$", r"$H(p,q)$", r"$H(p)$", r"$\mathrm{KL}(p\,\Vert\,q)$"],
                        align=["l", "r", "r", "r"], size=th.SIZE_SMALL)
        col = VGroup(f, tab).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Take the cross-entropy, and add and subtract the entropy of the truth. "
            "It splits into two parts. "
            "The first is the entropy of p, which is 1.21 nats here, and it does not depend on the model at all. "
            "The second is the Kullback-Leibler divergence: the extra cost of using q instead of p. "
            "Look at four models of the same context. "
            "The truth itself has divergence zero. "
            "A close model costs 0.007 extra. "
            "A model that over-favours door costs 0.12. "
            "A uniform guess costs 0.18. "
            "Training can only shrink the last column."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("Look at four models")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("The truth itself")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("A close model")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("A model that over")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("A uniform guess")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)
            t.wait_until("Training can only")
            self.play(FadeIn(kit.mark(VGroup(*[tab.cells[r][3] for r in range(5)]))), run_time=0.7)

    def floor(self):
        self.slide("floor", "Even a perfect model pays the entropy",
                   book_section="s-cross-entropy-entropy-and-kl-divergence")
        items = [("almost forced: 0.90 on one word", entropy(P_FORCED)),
                 ("two equally likely words", np.log(2)),
                 ("our context: door, window, ...", H4),
                 ("four equally likely words", np.log(4))]
        unit = 5.0 / np.log(4)
        rows = VGroup()
        labs = []
        for name, v in items:
            lab = kit.label(name, size=th.SIZE_LABEL, color=th.INK_2)
            labs.append(lab)
        wmax = max(l.width for l in labs)
        for lab, (name, v) in zip(labs, items):
            bar = Rectangle(width=v * unit, height=0.5, fill_color=self.color, fill_opacity=0.8, stroke_width=0)
            val = kit.label(f"{v:.2f}", size=th.SIZE_LABEL, color=th.INK_3)
            lab.move_to([-wmax / 2 + lab.width / 2 - lab.width / 2 * 0, 0, 0])
            row = VGroup(lab, bar, val)
            lab.move_to([0, 0, 0])
            bar.next_to(lab, RIGHT, buff=0.3)
            bar.align_to(lab, LEFT).shift(RIGHT * (wmax + 0.3))
            val.next_to(bar, RIGHT, buff=0.15)
            rows.add(row)
        rows.arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        for row in rows:
            row[1].align_to(rows, LEFT).shift(RIGHT * (wmax + 0.3))
            row[2].next_to(row[1], RIGHT, buff=0.15)
        foot = kit.prose(r"A perfect model still pays the entropy of its row, in nats per token.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The entropy is a floor. "
            "Even a perfect model, one that knows the truth exactly, pays the entropy at every token. "
            "Where the next word is almost forced, say with 0.9 on one word, that floor is low: 0.43 nats. "
            "Where two words are equally likely, it is 0.69. "
            "Our door and window context sits at 1.21. "
            "Four equally likely words give the highest floor, 1.39. "
            "Language is uncertain, so no amount of data or model size takes the loss to zero. "
            "Remember this floor, because it comes back in scaling laws."
        ) as t:
            t.wait_until("Where the next word")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.2), run_time=0.9)
            t.wait_until("Where two words")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.2), run_time=0.7)
            t.wait_until("Our door")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.2), run_time=0.7)
            t.wait_until("Four equally")
            self.play(FadeIn(rows[3], shift=RIGHT * 0.2), run_time=0.7)
            t.wait_until("Language is uncertain")
            self.play(FadeIn(foot), run_time=0.7)

    def gibbs(self):
        self.slide("gibbs", "Why the truth minimises the loss",
                   book_section="s-cross-entropy-entropy-and-kl-divergence")
        ax = kit.axes([0.2, 3.2, 1], [-1.8, 1.4, 1], width=4.8, height=3.6)
        curve = ax.plot(lambda x: float(np.log(x)), x_range=[0.2, 3.2, 0.02], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        x1, x2, xm = 0.5, 2.5, 1.5
        chord = Line(ax.c2p(x1, np.log(x1)), ax.c2p(x2, np.log(x2)), color=th.ORANGE, stroke_width=3)
        d1 = Dot(ax.c2p(x1, np.log(x1)), radius=0.07, color=th.ORANGE)
        d2 = Dot(ax.c2p(x2, np.log(x2)), radius=0.07, color=th.ORANGE)
        yc = (np.log(x1) + np.log(x2)) / 2
        dc = Dot(ax.c2p(xm, yc), radius=0.08, color=th.ORANGE)
        dl = Dot(ax.c2p(xm, np.log(xm)), radius=0.08, color=self.color)
        lc = kit.label("average of the logs", size=th.SIZE_LABEL, color=th.ORANGE).next_to(dc, DR, buff=0.12)
        ll = kit.label("log of the average", size=th.SIZE_LABEL, color=self.color).next_to(dl, UL, buff=0.12)
        plot = VGroup(ax, curve, chord, d1, d2, dc, dl, lc, ll)
        d = kit.Derivation([
            r"-\mathrm{KL}(p\,\Vert\,q) &= \sum_w p(w)\,\ln\frac{q(w)}{p(w)}",
            r"&\le \ln\sum_w p(w)\,\frac{q(w)}{p(w)}",
            r"&= \ln\sum_w q(w) \;\le\; \ln 1 = 0",
        ], size=th.SIZE_MATH_SMALL - 2)
        group = VGroup(plot, d).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Why is the divergence never negative? "
            "Because the logarithm is concave. "
            "Pick two points on its curve and join them with a chord. "
            "The chord lies below the curve, so the average of the logs is at most the log of the average. "
            "That is Jensen's inequality. "
            "Apply it to minus the divergence. "
            "Weighted by p, the average of the log of q over p is at most the log of the average. "
            "The p cancels, the q's add to at most one, and the log of one is zero. "
            "So the divergence is at least zero, and it is zero only when q equals p."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.0)
            t.wait_until("Pick two points")
            self.play(FadeIn(d1), FadeIn(d2), Create(chord), run_time=1.0)
            t.wait_until("The chord lies")
            self.play(FadeIn(dc), FadeIn(lc), FadeIn(dl), FadeIn(ll), run_time=1.0)
            t.wait_until("Apply it to")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Weighted by p")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The p cancels")
            self.play(d.show(2), run_time=1.2)

    def direction(self):
        self.slide("zero-cost", "A word with zero probability costs infinity",
                   book_section="s-cross-entropy-entropy-and-kl-divergence")
        series = [P4, Q_SPREAD, Q_ZERO]
        cols = [th.INK_4, self.colors[1], th.BAD]
        chart = grouped_bars(series, WORDS, ymax=0.7, width=8.2, height=3.0, colors=cols, show=[False, False, False])
        leg = kit.legend([(r"\text{truth } p", th.INK_4), (r"\text{model A}", self.colors[1]),
                          (r"\text{model B}", th.BAD)])
        res = VGroup(
            note(rf"A: $\mathrm{{KL}} = {KL_SPREAD:.3f}$", width=4.0),
            note(r"B: $H(p, q) = \infty$", width=4.0, color=th.BAD),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        side = VGroup(leg, res).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        group = VGroup(chart, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Here is what that means when a model is wrong. "
            "The truth gives 0.25 to window and 0.15 to letter. "
            "Model A is wrong but spreads its probability, and its divergence is only 0.037. "
            "Model B is more confident, and puts exactly zero on letter and bottle. "
            "Whenever a real writer chooses letter, model B pays minus the log of zero, which is infinity. "
            "So its cross-entropy is infinite, however good the rest of it is. "
            "Minimising this divergence pushes a model to leave some probability on everything the data contains. "
            "This mass-covering habit is one reason a model can put some probability on implausible words."
        ) as t:
            self.play(FadeIn(chart.base), FadeIn(chart.words), FadeIn(chart.rects[0]), FadeIn(leg[0]), run_time=1.0)
            t.wait_until("Model A is wrong")
            self.play(FadeIn(chart.rects[1]), FadeIn(leg[1]), FadeIn(res[0]), run_time=0.9)
            t.wait_until("Model B is more")
            self.play(FadeIn(chart.rects[2]), FadeIn(leg[2]), run_time=0.9)
            t.wait_until("Whenever a real")
            self.play(FadeIn(res[1]), run_time=0.8)
            t.wait_until("Minimising this")
            self.play(FadeIn(kit.mark(res)), run_time=0.6)

    def zero_counts(self):
        self.slide("zero-counts", "Counting words: the zero-count trap",
                   book_section="s-cross-entropy-entropy-and-kl-divergence")
        names = [f"w{i + 1}" for i in range(6)]
        cols = [self.color] * 5 + [th.BAD]
        bars = word_bars(COUNTS.astype(float), names, ymax=15, width=6.4, height=2.8, colors=cols, fmt="{:.0f}")
        side = VGroup(
            fm(r"\hat q_w = \frac{n_w}{30}"),
            note(r"$\hat q_{w_6} = 0$, but the true probability is $0.03$.", width=5.0, color=th.BAD),
            note(rf"A corpus of 30 tokens misses at least one word with probability ${P_ZERO_EXACT:.2f}$.", width=5.0),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(bars, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Build a model by counting, with no network at all. "
            "A vocabulary has six words, with true probabilities running from 0.40 down to 0.03. "
            "You read 30 tokens and count: 13, 9, 3, 3, 2, and 0. "
            "The maximum likelihood estimate is each count divided by 30. "
            "It gives the last word probability zero, although its true probability is 0.03. "
            "The first time that word appears in unseen text, the loss is infinite. "
            f"How often does this happen? A corpus of 30 tokens misses at least one of the six words with "
            f"probability {pct(P_ZERO_EXACT)} per cent. "
            "In other words, about one corpus in two."
        ) as t:
            self.play(FadeIn(bars.base), FadeIn(bars.words), run_time=0.6)
            t.wait_until("A vocabulary has")
            self.play(LaggedStart(*[GrowFromEdge(r, DOWN) for r in bars.rects], lag_ratio=0.15), FadeIn(bars.vals),
                      run_time=1.6)
            t.wait_until("The maximum likelihood")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("It gives the last")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("How often")
            self.play(FadeIn(side[2]), run_time=0.8)

    def smoothing(self):
        self.slide("smoothing", "Add a pseudo-count and the infinity goes away",
                   book_section="s-cross-entropy-entropy-and-kl-divergence")
        ax = kit.axes([-2, 1, 1], [1.45, 1.75, 0.1], width=7.4, height=3.7, show_y_axis=False)
        yt = ticks_y(ax, [(1.5, "1.5"), (1.6, "1.6"), (1.7, "1.7")])
        xt = ticks_x(ax, [(-2, "0.01"), (-1, "0.1"), (0, "1"), (1, "10")])
        xl = kit.math_label("a", color=th.INK_3).next_to(ax.c2p(1, 1.45), DOWN, buff=0.5).align_to(ax.c2p(1, 0), RIGHT)
        curve = smooth_line(ax, np.log10(A_GRID), SMOOTH, self.color)
        floor = hline(ax, H6)
        fl = kit.math_label(rf"H = {H6:.2f}", color=th.INK_3).next_to(ax.c2p(-2, H6), UP, buff=0.08).align_to(
            ax.c2p(-2, H6), LEFT).shift(RIGHT * 0.1)
        best = Dot(ax.c2p(np.log10(A_BEST), SMOOTH_MIN), radius=0.09, color=th.ORANGE)
        bl = kit.math_label(rf"{SMOOTH_MIN:.2f}", color=th.ORANGE).next_to(best, DOWN, buff=0.15)
        plot = VGroup(ax, xt, yt, xl, curve, floor, fl, best, bl)
        side = VGroup(
            fm(r"\hat q_w = \frac{n_w + a}{n + 6a}"),
            note(r"The posterior mean under a Dirichlet prior, chapter 17.", width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The repair is to add a small pseudo-count a to every word before dividing. "
            "This is add-a smoothing. "
            "It is also the posterior mean when you put a Dirichlet prior on the probabilities, the Bayesian "
            "account of chapter 17. "
            "The picture shows the expected loss on fresh text, averaged over 20,000 corpora, as a function of a. "
            f"With a tiny a, the loss is high, {SMOOTH[0]:.2f} at a equal to 0.01, because a missing word still "
            "gets almost nothing. "
            "With a large a, the estimate flattens towards uniform, and the loss rises again. "
            f"The best value lies between 1 and 2, giving {SMOOTH_MIN:.2f} against a floor of {H6:.2f}. "
            "Smoothing is a bias you accept in order to remove the infinite loss."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.9)
            t.wait_until("This is add")
            self.play(Create(ax), FadeIn(xt), FadeIn(yt), FadeIn(xl), run_time=0.8)
            t.wait_until("It is also")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("The picture shows")
            self.play(Create(floor), FadeIn(fl), run_time=0.7)
            t.wait_until("With a tiny a")
            self.play(Create(curve), run_time=t.until("The best value") - t.until("With a tiny a") + 0.5)
            t.wait_until("The best value")
            self.play(FadeIn(best, scale=0.5), FadeIn(bl), run_time=0.7)

    def bits(self):
        self.slide("bits", "Compare tokenisers in bits per character",
                   book_section="s-cross-entropy-entropy-and-kl-divergence")
        tok = [("A", 30, 2.0), ("B", 24, 2.5)]
        chars = 120
        rows = []
        for name, n, c in tok:
            rows.append([name, f"${n}$", f"${c:.1f}$", f"${np.exp(c):.2f}$", f"${n * c / chars:.2f}$",
                         f"${n * c / chars / np.log(2):.2f}$"])
        tab = kit.table(rows, header=["tokeniser", "tokens", "nats per token", "perplexity", "nats per char",
                                      "bits per char"],
                        align=["l", "r", "r", "r", "r", "r"], size=th.SIZE_SMALL)
        f = fm(r"1\ \text{nat} = \frac{1}{\ln 2}\ \text{bits} = 1.443\ \text{bits}")
        foot = kit.prose(r"One sentence of 120 characters, scored by two models with different tokenisers.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(foot, tab, f).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Losses are quoted in nats when the logarithm is natural, and in bits when it is base 2. "
            "One nat is 1.44 bits. "
            "There is a bigger problem. "
            "Two models can cut the same sentence into different numbers of tokens. "
            "A 120-character sentence is 30 tokens for tokeniser A and 24 for tokeniser B. "
            "A pays 2.0 nats a token, and B pays 2.5. "
            "Their perplexities look very different: 7.4 against 12.2. "
            "But each pays 60 nats for the whole sentence. "
            "Per character, both pay 0.5 nats, or 0.72 bits. "
            "Compare across tokenisers on bits per character, never on perplexity per token."
        ) as t:
            self.play(FadeIn(foot), Write(f), run_time=1.0)
            t.wait_until("There is a bigger")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("A 120-character")
            self.play(FadeIn(VGroup(*tab.cells[1][:2])), FadeIn(VGroup(*tab.cells[2][:2])), run_time=0.8)
            t.wait_until("A pays 2.0")
            self.play(FadeIn(tab.cells[1][2]), FadeIn(tab.cells[2][2]), run_time=0.7)
            t.wait_until("Their perplexities")
            self.play(FadeIn(tab.cells[1][3]), FadeIn(tab.cells[2][3]), run_time=0.7)
            t.wait_until("Per character")
            self.play(FadeIn(tab.cells[1][4]), FadeIn(tab.cells[2][4]), FadeIn(tab.cells[1][5]),
                      FadeIn(tab.cells[2][5]), run_time=0.8)
            t.wait_until("Compare across")
            self.play(FadeIn(kit.mark(VGroup(*[tab.cells[r][5] for r in (1, 2)]))), run_time=0.6)

    # Training as gradient descent --------------------------------------------

    def gradient(self):
        self.slide("gradient", "The gradient is predicted minus observed",
                   book_section="s-the-gradient-of-the-softmax-loss-and-what-temperature-does-to-entropy")
        d = kit.Derivation([
            r"\ell(z) &= -z_y + \ln\sum_v e^{z_v}",
            r"\frac{\partial \ell}{\partial z_w} &= -\mathbf 1\{w = y\} + \frac{e^{z_w}}{\sum_v e^{z_v}}",
            r"&= q_w - \mathbf 1\{w = y\}",
        ])
        foot = kit.prose(r"$y$ is the word that actually came next; $\mathbf 1\{w=y\}$ is $1$ for that word and $0$ "
                         r"for the others.", size=th.SIZE_SMALL, color=th.INK_3, width=10.0)
        col = VGroup(d, foot).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Next, training. "
            "A model outputs logits, and its loss for one observed word y is minus the logit of y, plus the log "
            "of the sum of e to every logit. "
            "Differentiate with respect to the logit of word w. "
            "The first term gives minus one if w is the observed word, and zero otherwise. "
            "The second term gives the softmax probability of w. "
            "The result is short: the predicted probability, minus an indicator of what happened. "
            "Every step of training follows it."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Differentiate")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("The result is short")
            self.play(d.show(2), run_time=1.0)
            self.play(FadeIn(kit.mark(d.lines[2])), FadeIn(foot), run_time=0.8)

    def gradient_bars(self):
        self.slide("gradient-bars", "Push up what happened, push down the rest",
                   book_section="s-the-gradient-of-the-softmax-loss-and-what-temperature-does-to-entropy")
        chart = grouped_bars([Q_G, ONEHOT, GRAD], WORDS, ymax=1.0, ymin=-1.0, width=9.6, height=3.0,
                             colors=[self.color, th.INK_4, th.ORANGE], show=[True, False, True])
        leg = kit.legend([(r"q", self.color), (r"\text{observed}", th.INK_4), (r"q - \text{observed}", th.ORANGE)])
        step = fm(r"z_w \leftarrow z_w - \eta\,\big(q_w - \mathbf 1\{w = y\}\big)")
        top = VGroup(chart, leg).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        group = VGroup(top, step).arrange(DOWN, buff=0.45)
        self.place(group)
        with self.narrate(
            "Here is one step with real numbers. "
            "The logits are 1.0, 0.5, 0, and minus 0.5, which give probabilities 0.46, 0.28, 0.17, and 0.10. "
            "The word that actually followed was window. "
            "So the target is a one for window and zeros elsewhere. "
            "Subtract, and the gradient is 0.46, minus 0.72, 0.17, and 0.10. "
            "Gradient descent moves each logit against its gradient. "
            "So the logit of window goes up, and every other logit goes down, in proportion to its probability. "
            "The gradient always adds to zero."
        ) as t:
            self.play(FadeIn(chart.base), FadeIn(chart.words), run_time=0.6)
            t.wait_until("The logits are")
            self.play(FadeIn(chart.rects[0]), FadeIn(chart.vals[0]), FadeIn(leg[0]), run_time=1.0)
            t.wait_until("The word that")
            self.play(FadeIn(chart.rects[1]), FadeIn(leg[1]), run_time=0.8)
            t.wait_until("Subtract, and")
            self.play(FadeIn(chart.rects[2]), FadeIn(chart.vals[2]), FadeIn(leg[2]), run_time=1.0)
            t.wait_until("Gradient descent moves")
            self.play(FadeIn(step), run_time=1.0)

    def training_run(self):
        self.slide("training-run", "Many steps match the observed frequencies",
                   book_section="s-the-gradient-of-the-softmax-loss-and-what-temperature-does-to-entropy")
        W, H = 5.0, 2.6
        frame = word_bars([0, 0, 0, 0], WORDS, ymax=0.6, width=W, height=H, colors=self.color, show_values=False)
        ax = kit.axes([0, STEPS, 20], [1.1, 1.4, 0.1], width=5.4, height=3.2, x_numbers=[0, 40, 80, 120],
                      x_label="step")
        yt = ticks_y(ax, [(v, f"{v:.1f}") for v in (1.1, 1.2, 1.3, 1.4)])
        tl = kit.label("observed frequency", size=th.SIZE_LABEL, color=th.ORANGE)
        tl.next_to(frame.words, DOWN, buff=0.25)
        group = VGroup(VGroup(frame, tl), VGroup(ax, yt)).arrange(RIGHT, buff=0.9)
        self.place(group)
        base = frame.base
        scale = base.get_length() / W
        unit = H / 0.6 * scale
        slot = W / 4 * scale
        x0 = base.get_left()[0]
        y0 = base.get_center()[1]
        k = ValueTracker(0)

        def q_at(kv):
            i = int(np.floor(kv))
            j = min(i + 1, STEPS)
            fr = kv - i
            return TRAJ_Q[i] * (1 - fr) + TRAJ_Q[j] * fr

        def live_bars():
            q = q_at(k.get_value())
            g = VGroup()
            for i, v in enumerate(q):
                h = max(v * unit, 0.02)
                r = Rectangle(width=slot * 0.6, height=h, fill_color=self.color, fill_opacity=0.8, stroke_width=0)
                r.move_to([x0 + slot * (i + 0.5), y0 + h / 2, 0])
                g.add(r)
            return g

        def live_loss():
            m = max(2, int(k.get_value()) + 1)
            return polyline(ax, np.arange(m), TRAJ_L[:m], self.color)

        ticks = VGroup(*[
            Line([x0 + slot * (i + 0.5) - slot * 0.4, y0 + f * unit, 0], [x0 + slot * (i + 0.5) + slot * 0.4, y0 + f * unit, 0],
                 color=th.ORANGE, stroke_width=4)
            for i, f in enumerate(FREQ)
        ])
        floor = hline(ax, HF, color=th.ORANGE)
        fl = kit.math_label(rf"H = {HF:.2f}", color=th.ORANGE).next_to(ax.c2p(STEPS, HF), UP, buff=0.1).align_to(
            ax.c2p(STEPS, HF), RIGHT)
        yl = kit.label("loss", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 1.4), UP, buff=0.12).align_to(
            ax.c2p(0, 1.4), LEFT)
        bars_live = always_redraw(live_bars)
        loss_live = always_redraw(live_loss)
        with self.narrate(
            "Repeat that over a whole corpus. "
            "In this context the data shows door 50 per cent of the time, window 30, letter 15, and bottle 5. "
            "Start with equal logits. "
            "Each step moves the logits by half the average gradient, which is predicted minus observed frequency. "
            "Watch the bars: they move to the observed frequencies, shown by the tick marks. "
            f"The loss on the right falls from {TRAJ_L[0]:.2f} towards {HF:.2f}, "
            "which is the entropy of the observed frequencies. "
            "It stops falling when predicted equals observed, because that is where the gradient is zero."
        ) as t:
            self.play(FadeIn(frame.base), FadeIn(frame.words), Create(ax), FadeIn(yt), FadeIn(yl), run_time=0.8)
            t.wait_until("In this context")
            self.play(FadeIn(ticks), FadeIn(tl), run_time=1.2)
            t.wait_until("Start with equal")
            self.add(bars_live, loss_live)
            t.wait_until("Each step moves")
            self.play(k.animate.set_value(STEPS), run_time=t.until("It stops falling") - t.until("Each step moves") + 1.0,
                      rate_func=rate_functions.ease_out_cubic)
            self.play(Create(floor), FadeIn(fl), run_time=0.7)

    def moment_match(self):
        self.slide("moment-match", "A language model is a logistic regression",
                   book_section="s-the-gradient-of-the-softmax-loss-and-what-temperature-does-to-entropy")
        f1 = fm(r"\frac1T\sum_{t=1}^{T} q_w(x_{<t}) \;=\; \frac{\#\{t : x_t = w\}}{T}")
        c1 = note(r"At the optimum the average predicted probability of each word equals its observed "
                  r"frequency, if the output layer has a bias for each word.", width=11.5, color=th.INK_3)
        f2 = fm(r"q_1 = \frac{1}{1 + e^{-\eta}}, \qquad \frac{\partial \ell}{\partial \eta} = q_1 - y")
        c2 = note(r"With two words this is the score of logistic regression, from chapter 23.", width=11.5,
                  color=th.INK_3)
        col = VGroup(f1, c1, f2, c2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        col[2].shift(DOWN * 0.3)
        col[3].shift(DOWN * 0.3)
        self.place(col)
        with self.narrate(
            "That stopping condition has a name. "
            "When the gradient is zero, the average predicted probability of each word equals its observed "
            "frequency. "
            "This is moment matching, the property of every canonical generalised linear model, from chapter 23. "
            "With two words, the probability of the first is one over one plus e to the minus eta, where eta is "
            "the difference of the logits. "
            "The gradient is q minus y, the score of logistic regression. "
            "The postgraduate lecture names this as the mean parameter of an exponential family. "
            "A language model is a multinomial logistic regression, with one difference. "
            "A network computes the features, instead of you."
        ) as t:
            self.play(Write(f1), run_time=1.4)
            t.wait_until("When the gradient")
            self.play(FadeIn(c1), run_time=0.8)
            t.wait_until("With two words")
            self.play(Write(f2), run_time=1.4)
            t.wait_until("The gradient is q")
            self.play(FadeIn(c2), run_time=0.8)

    def entropy_temp(self):
        self.slide("entropy-temperature", "Temperature controls the entropy",
                   book_section="s-the-gradient-of-the-softmax-loss-and-what-temperature-does-to-entropy")
        ax = kit.axes([0, 4.2, 1], [0, 1.6, 0.4], width=6.2, height=3.6, x_numbers=[1, 2, 3, 4])
        yt = ticks_y(ax, [(0.4, "0.4"), (0.8, "0.8"), (1.2, "1.2"), (1.6, "1.6")])
        taus = [0.25, 0.5, 1, 2, 4]
        curve = ax.plot(h_of_tau, x_range=[0.06, 4.2, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        ceil = hline(ax, np.log(4))
        cl = kit.math_label(r"\ln 4 = 1.39", color=th.INK_3).next_to(ax.c2p(4.2, np.log(4)), UP, buff=0.1).align_to(
            ax.c2p(4.2, 0), RIGHT)
        dots = dots_at(ax, taus, [h_of_tau(x) for x in taus], th.ORANGE)
        xl = kit.math_label(r"\tau", color=th.INK_3).next_to(ax.c2p(4.2, 0), DOWN, buff=0.5).align_to(
            ax.c2p(4.2, 0), RIGHT)
        plot = VGroup(ax, yt, curve, ceil, cl, dots, xl)
        tab = kit.table([[f"${x}$", f"${h_of_tau(x):.2f}$"] for x in taus], header=[r"$\tau$", r"$H$ (nats)"],
                        align=["r", "r"], size=th.SIZE_SMALL)
        zn = note(r"logits $(1.5, 1.0, 0.2, -0.5)$", width=5.0, color=th.INK_3)
        side = VGroup(zn, tab).arrange(DOWN, buff=0.4)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "The undergraduate lecture reshapes the distribution with temperature. "
            "Here is what that does to uncertainty. "
            "Take logits 1.5, 1.0, 0.2, and minus 0.5. "
            f"At temperature 0.25 the entropy is {h_of_tau(0.25):.2f} nats. At 0.5 it is {h_of_tau(0.5):.2f}. "
            f"At 1 it is {h_of_tau(1):.2f}, at 2 it is {h_of_tau(2):.2f}, and at 4 it is {h_of_tau(4):.2f}. "
            "It rises with temperature and flattens towards the ceiling, the log of 4, which is 1.39. "
            "As temperature falls towards zero, the entropy falls to zero: all the probability goes to the "
            "largest logit, as long as one logit is strictly the largest."
        ) as t:
            self.play(Create(ax), FadeIn(yt), FadeIn(xl), FadeIn(zn), run_time=0.9)
            t.wait_until("Here is what")
            self.play(Create(curve), run_time=1.4)
            t.wait_until("Take logits")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("At temperature 0.25")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(dots[0], scale=0.5), run_time=0.6)
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(dots[1], scale=0.5), run_time=0.6)
            t.wait_until("At 1 it is")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(dots[2], scale=0.5), run_time=0.6)
            self.play(FadeIn(VGroup(*tab.cells[4])), FadeIn(dots[3], scale=0.5), run_time=0.6)
            self.play(FadeIn(VGroup(*tab.cells[5])), FadeIn(dots[4], scale=0.5), run_time=0.6)
            t.wait_until("It rises with")
            self.play(Create(ceil), FadeIn(cl), run_time=0.8)

    def entropy_derive(self):
        self.slide("entropy-derivation", "Why entropy always rises with temperature",
                   book_section="s-the-gradient-of-the-softmax-loss-and-what-temperature-does-to-entropy")
        d = kit.Derivation([
            r"H(\lambda) &= \ln Z(\lambda) - \lambda\,\mathbb{E}_q[z], \qquad \lambda = 1/\tau",
            r"\tfrac{d}{d\lambda}\ln Z &= \mathbb{E}_q[z], \qquad \tfrac{d}{d\lambda}\mathbb{E}_q[z] = \operatorname{Var}_q(z)",
            r"\frac{dH}{d\lambda} &= -\lambda\operatorname{Var}_q(z)",
            r"\frac{dH}{d\tau} &= \frac{\operatorname{Var}_q(z)}{\tau^{3}} \;\ge\; 0",
        ], size=th.SIZE_MATH_SMALL - 2)
        foot = kit.prose(
            rf"Logits $(1.5, 1.0, 0.2, -0.5)$ at $\tau = 1$: $\operatorname{{Var}}_q(z) = {VAR_Z:.2f}$, "
            rf"and a central difference of $H$ gives ${DH_FD:.2f}$.", size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(d, foot).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Is this rise a coincidence of these logits? "
            "No. Write lambda for one over temperature. "
            "The entropy is the log of the normaliser Z, minus lambda times the average logit. "
            "Two facts do the work. "
            "The derivative of log Z is the average logit. "
            "The derivative of the average logit is its variance. "
            "Substitute, and the derivative of the entropy with respect to lambda is minus lambda times the "
            "variance of the logits under q. "
            "That is negative, so entropy falls as lambda rises. "
            "In temperature terms, entropy rises at a rate of variance over temperature cubed, unless all the "
            "logits are equal. "
            f"For our logits at temperature 1, the variance is {VAR_Z:.2f}, and a numerical slope agrees."
        ) as t:
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Two facts do")
            self.play(d.show(1), run_time=1.6)
            t.wait_until("Substitute, and")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("In temperature terms")
            self.play(d.show(3), run_time=1.2)
            t.wait_until("For our logits")
            self.play(FadeIn(foot), run_time=0.8)

    # Scaling laws with a floor -------------------------------------------------

    def floor_curve(self):
        self.slide("floor-curve", "A scaling law needs a floor",
                   book_section="s-fitting-a-scaling-law-and-the-floor-the-straight-line-ignores")
        ax = kit.axes([7, 12, 1], [1.5, 3.5, 0.5], width=6.6, height=3.7, x_numbers=[7, 8, 9, 10, 11, 12],
                      y_numbers=[2, 3], x_label=r"\log_{10} N")
        curve = ax.plot(lambda x: true_loss(10**x), x_range=[7, 12, 0.02], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        floor = hline(ax, E_T, color=th.ORANGE)
        fl = kit.math_label(r"E = 1.7", color=th.ORANGE).next_to(ax.c2p(12, E_T), DOWN, buff=0.12).align_to(
            ax.c2p(12, 0), RIGHT)
        plot = VGroup(ax, curve, floor, fl)
        side = VGroup(
            fm(r"L(N) = E + \frac{A}{N^{\alpha}}"),
            note(r"$E$ is the irreducible loss, $N$ the parameter count.", width=4.6, color=th.INK_3),
            note(r"Here $E = 1.7$, $A = 400$, $\alpha = 0.34$.", width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The undergraduate lecture fitted a straight line on log axes. "
            "The entropy floor says that cannot hold for ever, because the loss cannot fall below the entropy "
            "of the text. "
            "A form with an explicit floor writes the loss as E, plus A over N to the power alpha. "
            "Here E is the irreducible loss, N is the number of parameters, and alpha is the exponent. "
            "I will use E equal to 1.7, A equal to 400, and alpha equal to 0.34. "
            "The loss falls steeply at first, then flattens against the floor. "
            "Extra parameters help only with the part above the floor."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("A form with")
            self.play(Write(side[0]), run_time=1.2)
            t.wait_until("Here E is")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("I will use")
            self.play(FadeIn(side[2]), run_time=0.7)
            t.wait_until("The loss falls steeply")
            self.play(Create(curve), run_time=1.6)
            t.wait_until("Extra parameters")
            self.play(Create(floor), FadeIn(fl), run_time=0.8)

    def six_runs(self):
        self.slide("six-runs", "Six training runs",
                   book_section="s-fitting-a-scaling-law-and-the-floor-the-straight-line-ignores")
        ax = kit.axes([6.8, 9.2, 0.5], [1.9, 3.6, 0.5], width=5.8, height=3.7, x_numbers=[7, 8, 9],
                      y_numbers=[2, 3], x_label=r"\log_{10} N")
        curve = ax.plot(lambda x: true_loss(10**x), x_range=[6.8, 9.2, 0.02], color=th.INK_4, stroke_width=3)
        dots = dots_at(ax, LOGN, LOSS_RUNS, self.color, radius=0.1)

        def nlabel(n):
            return "1B" if n >= 1e9 else f"{n / 1e6:.0f}M"

        tab = kit.table([[nlabel(n), f"${v:.2f}$"] for n, v in zip(N_RUNS, LOSS_RUNS)],
                        header=["parameters", "loss"], align=["r", "r"], size=th.SIZE_SMALL)
        group = VGroup(VGroup(ax, curve, dots), tab).arrange(RIGHT, buff=0.9)
        self.place(group)
        with self.narrate(
            "In practice you have only a few training runs. "
            "Take six model sizes, from ten million to a billion parameters, evenly spaced on a log scale. "
            "Each has a measured loss, which is the truth times a small random wobble of about 0.5 per cent. "
            f"The smallest model reaches {LOSS_RUNS[0]:.2f}, and the largest {LOSS_RUNS[-1]:.2f}. "
            "All six lie close to the smooth curve. "
            "Everything that follows is about what you can and cannot learn from these six points."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Take six model")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.3), FadeIn(tab.rules),
                      FadeIn(VGroup(*tab.cells[0])), run_time=2.0)
            t.wait_until("Each has a measured")
            self.play(*[FadeIn(VGroup(*tab.cells[i])) for i in range(1, 7)], run_time=1.4)
            t.wait_until("All six lie")
            self.play(Create(curve), run_time=1.0)

    def naive_line(self):
        self.slide("naive-line", "A straight line gets the exponent wrong",
                   book_section="s-fitting-a-scaling-law-and-the-floor-the-straight-line-ignores")
        lo, hi = 0.28, 0.56
        ax = kit.axes([6.8, 9.2, 0.5], [lo, hi, 0.1], width=6.4, height=3.7, x_numbers=[7, 8, 9],
                      x_label=r"\log_{10} N")
        yt = ticks_y(ax, [(np.log10(v), f"{v:g}") for v in (2, 2.5, 3)])
        yl = kit.label("loss, log scale", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(6.8, hi), UP, buff=0.15).align_to(
            ax.c2p(6.8, hi), LEFT)
        dots = dots_at(ax, LOGN, np.log10(LOSS_RUNS), self.color, radius=0.1)

        def line_y(x):
            return (ICPT_N + SLOPE_N * x * np.log(10)) / np.log(10)

        line = Line(ax.c2p(6.9, line_y(6.9)), ax.c2p(9.1, line_y(9.1)), color=th.ORANGE, stroke_width=4)
        plot = VGroup(ax, yt, yl, dots, line)
        side = VGroup(
            fm(rf"\hat\alpha = {ALPHA_NAIVE:.3f}"),
            note(r"True exponent: $\alpha = 0.34$.", width=4.2, color=th.BAD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Fit the straight line of chapter 4 to the logs of these six points. "
            "It looks like a good fit. "
            f"Its slope gives an exponent estimate of {ALPHA_NAIVE:.2f}. "
            "The true exponent is 0.34. "
            "The line is not wrong about the data. "
            "But the floor bends the curve, and the line averages that bend into a shallow slope. "
            "The estimate is less than a third of the truth."
        ) as t:
            self.play(Create(ax), FadeIn(yt), FadeIn(yl), FadeIn(dots), run_time=1.0)
            t.wait_until("Fit the straight")
            self.play(Create(line), run_time=1.2)
            t.wait_until("Its slope gives")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("The true exponent")
            self.play(FadeIn(side[1]), run_time=0.8)

    def floor_removed(self):
        self.slide("floor-removed", "With the floor removed, the line returns",
                   book_section="s-fitting-a-scaling-law-and-the-floor-the-straight-line-ignores")
        off = 0.6

        def Y(v):
            return float(np.log10(v)) + off

        ax = kit.axes([6.8, 9.2, 0.5], [0.0, 1.0, 0.2], width=6.4, height=3.7, x_numbers=[7, 8, 9],
                      x_label=r"\log_{10} N")
        yt = ticks_y(ax, [(Y(v), f"{v:g}") for v in (0.4, 1, 2)])
        yl = kit.label("loss minus floor, log scale", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax.c2p(6.8, 1.0), UP, buff=0.15).align_to(ax.c2p(6.8, 1.0), LEFT)
        dots = dots_at(ax, LOGN, [Y(v - E_T) for v in LOSS_RUNS], self.color, radius=0.1)

        def line_y(x):
            return (_b[0] + _b[1] * x * np.log(10)) / np.log(10) + off

        line = Line(ax.c2p(6.9, line_y(6.9)), ax.c2p(9.1, line_y(9.1)), color=th.ORANGE, stroke_width=4)
        plot = VGroup(ax, yt, yl, dots, line)
        side = VGroup(
            fm(rf"\hat\alpha = {ALPHA_FLOOR:.3f} \pm {SE_FLOOR:.3f}"),
            note(r"True exponent: $\alpha = 0.34$.", width=4.6, color=th.GOOD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Suppose you knew the floor was 1.7. "
            "Subtract it from every loss before taking logs. "
            "The six points then fall on a straight line. "
            f"Its slope gives {ALPHA_FLOOR:.2f}, with a standard error of {SE_FLOOR:.3f}. "
            "That is close to the truth. "
            "The lesson is that a straight line is the right model for the part of the loss above the floor, "
            "and the wrong model for the whole loss. "
            "But who tells you the floor?"
        ) as t:
            self.play(Create(ax), FadeIn(yt), FadeIn(yl), run_time=0.8)
            t.wait_until("Subtract it from")
            self.play(FadeIn(dots), run_time=1.0)
            t.wait_until("The six points then")
            self.play(Create(line), run_time=1.0)
            t.wait_until("Its slope gives")
            self.play(Write(side[0]), FadeIn(side[1]), run_time=1.2)

    def extrapolate(self):
        self.slide("extrapolate", "The difference shows when you extrapolate",
                   book_section="s-fitting-a-scaling-law-and-the-floor-the-straight-line-ignores")
        ax = kit.axes([7, 11, 1], [1.0, 3.6, 0.5], width=6.8, height=3.9, x_numbers=[7, 8, 9, 10, 11],
                      x_label=r"\log_{10} N")
        yt = ticks_y(ax, [(v, f"{v:g}") for v in (1.0, 2.0, 3.0)])
        shade = Rectangle(width=ax.c2p(9, 0)[0] - ax.c2p(7, 0)[0], height=ax.c2p(0, 3.6)[1] - ax.c2p(0, 1.0)[1],
                          fill_color=th.MARK, fill_opacity=0.5, stroke_width=0)
        shade.move_to([(ax.c2p(9, 0)[0] + ax.c2p(7, 0)[0]) / 2, (ax.c2p(0, 3.6)[1] + ax.c2p(0, 1.0)[1]) / 2, 0])
        truth = ax.plot(lambda x: true_loss(10**x), x_range=[7, 11, 0.02], color=th.INK_4, stroke_width=7)
        naive = ax.plot(lambda x: naive_loss(10**x), x_range=[7, 11, 0.02], color=th.BAD, stroke_width=4)
        fl = ax.plot(lambda x: floor_loss(10**x), x_range=[7, 11, 0.02], color=self.color, stroke_width=4)
        floor = hline(ax, E_T, color=th.ORANGE)
        end_n = Dot(ax.c2p(11, naive_loss(1e11)), radius=0.09, color=th.BAD)
        end_f = Dot(ax.c2p(11, floor_loss(1e11)), radius=0.09, color=self.color)
        ln = kit.math_label(rf"{naive_loss(1e11):.2f}", color=th.BAD).next_to(end_n, RIGHT, buff=0.15)
        lf = kit.math_label(rf"{floor_loss(1e11):.2f}", color=self.color).next_to(end_f, RIGHT, buff=0.15)
        leg = kit.legend([(r"\text{line, no floor}", th.BAD), (r"\text{fit with floor}", self.color),
                          (r"\text{truth}", th.INK_4)])
        plot = VGroup(ax, yt, shade, truth, naive, fl, floor, end_n, end_f, ln, lf)
        group = VGroup(plot, leg).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        self.place(group)
        with self.narrate(
            "Extrapolation is the reason to fit a scaling law at all. "
            "The shaded band is the range of the six runs. "
            "Extend both fits to 100 billion parameters, a hundred times the largest run. "
            f"The straight line predicts a loss of {naive_loss(1e11):.2f}, which is below the floor of 1.7, "
            "so it is impossible. "
            f"The fit with a floor predicts {floor_loss(1e11):.2f}, against a true value of {true_loss(1e11):.2f}. "
            "Same data, same least squares, and a wrong functional form is out by more than half a nat."
        ) as t:
            self.play(Create(ax), FadeIn(yt), FadeIn(shade), Create(truth), Create(floor), FadeIn(leg[2]),
                      run_time=1.4)
            t.wait_until("Extend both")
            self.play(Create(naive), Create(fl), FadeIn(leg[0]), FadeIn(leg[1]), run_time=1.6)
            t.wait_until("The straight line predicts")
            self.play(FadeIn(end_n, scale=0.5), FadeIn(ln), run_time=0.8)
            t.wait_until("The fit with a floor")
            self.play(FadeIn(end_f, scale=0.5), FadeIn(lf), run_time=0.8)

    def floor_unknown(self):
        self.slide("floor-unknown", "In practice the floor is estimated too",
                   book_section="s-fitting-a-scaling-law-and-the-floor-the-straight-line-ignores")
        ax = kit.axes([1.5, 1.9, 0.1], [0.26, 0.42, 0.04], width=5.8, height=3.7, y_label=r"\hat\alpha")
        xt = ticks_x(ax, [(1.5, "1.5"), (1.6, "1.6"), (1.7, "1.7"), (1.8, "1.8"), (1.9, "1.9")])
        yt = ticks_y(ax, [(0.28, "0.28"), (0.32, "0.32"), (0.36, "0.36"), (0.40, "0.40")])
        pts = kit.scatter(ax, FITS[:400, 0], FITS[:400, 1], color=self.color, radius=0.04, opacity=0.5)
        truth = Dot(ax.c2p(E_T, ALPHA_T), radius=0.1, color=th.ORANGE)
        xlab = kit.math_label("E", color=th.INK_3).next_to(xt, DOWN, buff=0.15).align_to(ax.c2p(1.9, 0.26), RIGHT)
        plot = VGroup(ax, xt, yt, pts, truth, xlab)
        side = VGroup(
            note(rf"correlation ${FIT_CORR:.2f}$", width=4.4),
            note(rf"$\hat\alpha$: ${FIT_A_LO:.2f}$ to ${FIT_A_HI:.2f}$", width=4.4),
            note(rf"$\hat E$: ${FIT_E_LO:.2f}$ to ${FIT_E_HI:.2f}$", width=4.4),
            note(r"orange dot: the truth", width=4.4, color=th.ORANGE),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "In practice you estimate the floor along with the exponent. "
            "The model is then nonlinear in its parameters, and the estimates trade off against each other. "
            "I simulated the six runs a thousand times with fresh noise, and refitted all three parameters "
            "each time. "
            "Each dot is one refit. "
            f"They form a narrow ridge: when the floor estimate is high, the exponent estimate is high too, with "
            f"correlation {FIT_CORR:.2f}. "
            f"The middle 95 per cent of exponent estimates runs from {FIT_A_LO:.2f} to {FIT_A_HI:.2f}, and of "
            f"floor estimates from {FIT_E_LO:.2f} to {FIT_E_HI:.2f}. "
            "Honest uncertainty about a scaling law lives in that ridge, not in a single standard error."
        ) as t:
            self.play(Create(ax), FadeIn(xt), FadeIn(yt), FadeIn(xlab), run_time=0.9)
            t.wait_until("I simulated")
            self.play(FadeIn(truth, scale=0.5), run_time=0.5)
            t.wait_until("Each dot is")
            self.play(LaggedStart(*[FadeIn(p) for p in pts], lag_ratio=0.005), run_time=3.0)
            t.wait_until("They form a narrow")
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("The middle 95")
            self.play(FadeIn(side[1]), FadeIn(side[2]), FadeIn(side[3]), run_time=1.0)

    def compute_optimal(self):
        self.slide("compute-optimal", "Splitting a compute budget",
                   book_section="s-fitting-a-scaling-law-and-the-floor-the-straight-line-ignores")
        d = kit.Derivation([
            r"L(N, D) &= E + \frac{A}{N^{\alpha}} + \frac{B}{D^{\beta}}, \qquad C \approx 6ND",
            r"f(N) &= A N^{-\alpha} + B\Big(\frac{6N}{C}\Big)^{\beta}",
            r"f'(N) &= 0",
            r"N_{\mathrm{opt}} &\propto C^{\beta/(\alpha+\beta)}, \qquad D_{\mathrm{opt}} \propto C^{\alpha/(\alpha+\beta)}",
        ], size=th.SIZE_MATH_SMALL - 2)
        foot = kit.prose(
            rf"With $\alpha \approx 0.34$ and $\beta \approx 0.28$ (Hoffmann et al., 2022) the exponents are ${EXP_N:.2f}$ for parameters and "
            rf"${EXP_D:.2f}$ for tokens.", size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(d, foot).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "A second question: given a compute budget C, how big a model, and how much data? "
            "Training compute is about 6 times N times D. "
            "Substitute D equals C over 6N into the loss, and the two terms pull in opposite directions. "
            "Set the derivative with respect to N to zero. "
            "The optimal model size grows as C to the power beta over alpha plus beta. "
            "The optimal data size grows as C to the power alpha over alpha plus beta. "
            f"With the values 0.34 and 0.28 that Hoffmann and colleagues published in 2022, those exponents are "
            f"{EXP_N:.2f} and {EXP_D:.2f}. "
            "Parameters and tokens should grow at similar rates."
        ) as t:
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Substitute D")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("Set the derivative")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("The optimal model size")
            self.play(d.show(3), run_time=1.6)
            t.wait_until("With the values")
            self.play(FadeIn(foot), run_time=0.8)

    def ratio_wobble(self):
        self.slide("ratio-wobble", "Exponents are ratios of estimates",
                   book_section="s-fitting-a-scaling-law-and-the-floor-the-straight-line-ignores")
        deltas = (-0.03, 0, 0.03)
        rows = []
        for i, da in enumerate(deltas):
            rows.append([rf"$\alpha = {ALPHA_C + da:.2f}$"] + [f"${WOBBLE[i][j]:.2f}$" for j in range(3)])
        tab = kit.table(rows, header=[""] + [rf"$\beta = {BETA_C + db:.2f}$" for db in deltas],
                        align=["l", "r", "r", "r"], size=th.SIZE_SMALL)
        cap = kit.prose(r"The parameter exponent $\beta/(\alpha+\beta)$ when each fitted exponent moves by $0.03$ around the "
                        r"Hoffmann et al.\ (2022) values. Besiroglu et al.\ (2024) found their reported intervals implausibly narrow.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=10.5)
        col = VGroup(cap, tab).arrange(DOWN, buff=0.55)
        self.place(col)
        flat = [v for r in WOBBLE for v in r]
        with self.narrate(
            "These exponents are ratios of estimated quantities, so their errors compound. "
            "Here is the exponent for parameters, beta over alpha plus beta, with alpha and beta each moved "
            "by 0.03 either way. "
            f"The central value is {WOBBLE[1][1]:.2f}. "
            f"Across the nine cells it runs from {min(flat):.2f} to {max(flat):.2f}. "
            "Besiroglu and colleagues, in 2024, tried to replicate the Hoffmann fit, and found its reported "
            "intervals implausibly narrow for the number of training runs involved. "
            "When you read a compute-optimal recommendation, look for the interval, and be wary of one that is "
            "too tight."
        ) as t:
            self.play(FadeIn(cap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.9)
            t.wait_until("Here is the exponent")
            self.play(*[FadeIn(VGroup(*tab.cells[i])) for i in range(1, 4)], run_time=1.4)
            t.wait_until("The central value")
            self.play(FadeIn(kit.mark(tab.cells[2][2])), run_time=0.7)
            t.wait_until("Across the nine")
            self.play(FadeIn(kit.mark(VGroup(tab.cells[1][1], tab.cells[3][3]), color=th.tint(th.ORANGE, 0.3))),
                      run_time=0.8)

    # Calibration done properly -------------------------------------------------

    def ece_diagram(self):
        self.slide("ece-diagram", "A perfect model gets a positive error",
                   book_section="s-measuring-calibration-properly")
        ax = kit.axes([0.5, 1.0, 0.1], [0.5, 1.0, 0.1], width=4.4, height=4.0, y_label=r"\text{accuracy}")
        xt = ticks_x(ax, [(v, f"{v:.1f}") for v in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)])
        yt = ticks_y(ax, [(v, f"{v:.1f}") for v in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)])
        diag = DashedLine(ax.c2p(0.5, 0.5), ax.c2p(1.0, 1.0), color=th.INK_4, stroke_width=th.STROKE_AXIS)
        gaps = VGroup(*[Line(ax.c2p(c, c), ax.c2p(c, a), color=th.ORANGE, stroke_width=4) for c, a in DEMO_PTS])
        dots = VGroup(*[Dot(ax.c2p(c, a), radius=0.09, color=self.color) for c, a in DEMO_PTS])
        xlab = kit.math_label(r"\text{confidence}", color=th.INK_3).next_to(xt, DOWN, buff=0.15)
        plot = VGroup(ax, xt, yt, diag, gaps, dots, xlab)
        side = VGroup(
            fm(r"\mathrm{ECE} = \sum_{m} \frac{|B_m|}{n}\,\big|\mathrm{acc}_m - \mathrm{conf}_m\big|"),
            note(rf"200 predictions, ten equal bins over confidence $0.5$ to $1$: $\mathrm{{ECE}} = {ECE_DEMO:.2f}$", width=5.6, color=th.ORANGE),
        ).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Chapter 16 asks whether a 95 per cent interval covers the truth 95 per cent of the time. "
            "Calibration asks the same of a model. "
            "The usual summary is the expected calibration error. "
            "Sort the predictions into ten equal bins over confidence 0.5 to 1, then average the gap between each bin's accuracy and its "
            "stated confidence, weighted by bin size. "
            "Here is a model that is perfectly calibrated by construction: it is right with exactly the "
            "probability it states. "
            f"With 200 predictions in those ten bins, its error is still {ECE_DEMO:.2f}. "
            "The dots wobble off the diagonal by chance alone, and the absolute value turns every wobble into a "
            "positive gap."
        ) as t:
            self.play(Create(ax), FadeIn(xt), FadeIn(yt), FadeIn(xlab), Create(diag), run_time=1.0)
            t.wait_until("The usual summary")
            self.play(Write(side[0]), run_time=1.4)
            t.wait_until("Here is a model")
            self.play(FadeIn(dots), run_time=1.0)
            t.wait_until("With 200 predictions")
            self.play(Create(gaps), FadeIn(side[1]), run_time=1.2)

    def ece_noise(self):
        self.slide("ece-noise", "How large is the noise floor?", book_section="s-measuring-calibration-properly")
        edges = np.linspace(0.0, 0.16, 17)
        dens, _ = np.histogram(ECE200, bins=edges, density=True)
        ax = kit.axes([0, 0.16, 0.04], [0, dens.max() * 1.15, 10], width=7.4, height=3.6, show_y_axis=False,
                      x_numbers=[0, 0.04, 0.08, 0.12, 0.16], decimals=2, x_label=r"\mathrm{ECE}")
        hist = kit.bars(ax, edges, dens, color=self.color)
        top = dens.max() * 1.1
        v200 = kit.vline(ax, ECE200.mean(), top, color=th.BAD)
        l200 = kit.math_label(rf"{ECE200.mean():.3f}", color=th.BAD).next_to(ax.c2p(ECE200.mean(), top), UP, buff=0.08)
        v2000 = kit.vline(ax, ECE2000.mean(), top, color=th.GOOD)
        l2000 = kit.math_label(rf"{ECE2000.mean():.3f}", color=th.GOOD).next_to(ax.c2p(ECE2000.mean(), top), UP,
                                                                              buff=0.08)
        cap = kit.prose(rf"Perfectly calibrated models, $n = 200$: 3000 simulated. Lines: mean error at $n = 200$ "
                        rf"(red) and $n = 2000$ (green).", size=th.SIZE_LABEL, color=th.INK_3, width=9.0)
        col = VGroup(VGroup(ax, hist, v200, l200, v2000, l2000), cap).arrange(DOWN, buff=0.4)
        self.place(col)
        lo95, hi95 = np.percentile(ECE200, [5, 95])
        with self.narrate(
            "How large is this noise? "
            "I simulated 3000 perfectly calibrated models, with 200 predictions each. "
            "The histogram shows their error. "
            f"It averages {ECE200.mean():.2f}, and 90 per cent of the values lie between {lo95:.2f} and "
            f"{hi95:.2f}. "
            f"So a reported error of {ECE200.mean():.2f} on 200 predictions is what a perfect model would give. "
            f"With 2000 predictions, the average drops to {ECE2000.mean():.2f}. "
            "The noise shrinks with the square root of the sample size, like every standard error in this book. "
            "Before you compare two models' calibration errors, ask how many predictions each one used."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The histogram shows")
            self.play(FadeIn(hist), FadeIn(cap), run_time=1.4)
            t.wait_until("It averages")
            self.play(Create(v200), FadeIn(l200), run_time=0.8)
            t.wait_until("With 2000")
            self.play(Create(v2000), FadeIn(l2000), run_time=0.8)

    def ece_bins(self):
        self.slide("ece-bins", "More bins, more bias", book_section="s-measuring-calibration-properly")
        bars = word_bars(BIN_MEANS, [str(m) for m in BIN_COUNTS], ymax=0.12, width=6.2, height=3.0,
                         colors=self.color, fmt="{:.3f}")
        cap = kit.label("number of bins", size=th.SIZE_LABEL, color=th.INK_3).next_to(bars.words, DOWN, buff=0.25)
        side = VGroup(
            note(r"A perfectly calibrated model, $500$ predictions.", width=4.6, color=th.INK_3),
            note(r"Average $\mathrm{ECE}$ over $1500$ simulated models for each bin count.", width=4.6,
                 color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(bars, cap), side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "The measure also depends on the number of bins. "
            "Keep the model perfectly calibrated, and the data at 500 predictions. "
            f"With 5 bins the average error is {BIN_MEANS[0]:.3f}. "
            f"With 10 bins it is {BIN_MEANS[1]:.3f}, with 20 it is {BIN_MEANS[2]:.3f}, and with 50 bins it is "
            f"{BIN_MEANS[3]:.3f}. "
            "More bins leave fewer predictions in each one, so each bin's accuracy is noisier. "
            "The error grows even though nothing about the model changed. "
            "Two papers that quote different binnings are not comparable."
        ) as t:
            self.play(FadeIn(bars.base), FadeIn(bars.words), FadeIn(cap), FadeIn(side), run_time=0.8)
            t.wait_until("With 5 bins")
            self.play(GrowFromEdge(bars.rects[0], DOWN), FadeIn(bars.vals[0]), run_time=0.6)
            t.wait_until("With 10 bins")
            for i in (1, 2, 3):
                self.play(GrowFromEdge(bars.rects[i], DOWN), FadeIn(bars.vals[i]), run_time=0.6)
            t.wait_until("More bins leave")
            self.play(FadeIn(kit.mark(side[1])), run_time=0.5)

    def proper_curves(self):
        self.slide("proper-curves", "Scores that reward honesty", book_section="s-measuring-calibration-properly")
        p = P_BELIEF

        def brier(q):
            return p * (1 - q) ** 2 + (1 - p) * q**2

        def logs(q):
            return -(p * np.log(q) + (1 - p) * np.log(1 - q))

        def absr(q):
            return p * (1 - q) + (1 - p) * q

        ax = kit.axes([0.2, 1.0, 0.2], [0, 1.2, 0.4], width=6.8, height=3.8, x_numbers=[0.2, 0.4, 0.6, 0.8, 1.0],
                      decimals=1, x_label=r"\text{reported } q")
        c1 = ax.plot(brier, x_range=[0.2, 0.99, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        c2 = ax.plot(logs, x_range=[0.2, 0.99, 0.01], color=th.ORANGE, stroke_width=th.STROKE_CURVE)
        c3 = ax.plot(absr, x_range=[0.2, 0.99, 0.01], color=th.BAD, stroke_width=th.STROKE_CURVE)
        m1 = Dot(ax.c2p(p, brier(p)), radius=0.09, color=self.color)
        m2 = Dot(ax.c2p(p, logs(p)), radius=0.09, color=th.ORANGE)
        m3 = Dot(ax.c2p(0.99, absr(0.99)), radius=0.09, color=th.BAD)
        leg = kit.legend([(r"\text{Brier score}", self.color), (r"\text{log score}", th.ORANGE),
                          (r"\text{absolute error}", th.BAD)])
        note1 = note(r"Belief: $p = 0.7$", width=4.0, color=th.INK_3)
        side = VGroup(leg, note1).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        plot = VGroup(ax, c1, c2, c3, m1, m2, m3)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "A scoring rule avoids binning. "
            "It gives each reported probability q a score against what happened. "
            "It is proper if a forecaster who truly believes 0.7 does best, on average, by reporting 0.7. "
            "Plot the expected score against the reported q, for a belief of 0.7. "
            "The Brier score, the squared error, is lowest at 0.7. "
            "So is the log score, which is the cross-entropy that trains the model. "
            "The absolute error is lowest at 1: it rewards a forecaster for pretending to be certain. "
            "Proper scores keep forecasters honest, and improper ones teach models to overstate."
        ) as t:
            self.play(Create(ax), FadeIn(note1), run_time=0.8)
            t.wait_until("The Brier score")
            self.play(Create(c1), FadeIn(leg[0]), run_time=1.0)
            self.play(FadeIn(m1, scale=0.5), run_time=0.4)
            t.wait_until("So is the log")
            self.play(Create(c2), FadeIn(leg[1]), run_time=1.0)
            self.play(FadeIn(m2, scale=0.5), run_time=0.4)
            t.wait_until("The absolute error")
            self.play(Create(c3), FadeIn(leg[2]), run_time=1.0)
            self.play(FadeIn(m3, scale=0.5), run_time=0.4)

    def brier_derive(self):
        self.slide("brier-derivation", "Why the Brier score is proper", book_section="s-measuring-calibration-properly")
        d = kit.Derivation([
            r"\mathbb{E}\big[(q - Y)^2\big] &= p(1-q)^2 + (1-p)\,q^2",
            r"&= (q - p)^2 + p(1-p)",
        ])
        d2 = kit.Derivation([
            r"\mathbb{E}\,|q - Y| &= p(1-q) + (1-p)\,q = p + q\,(1 - 2p)",
        ])
        c1 = note(r"Smallest at $q = p$; the leftover $p(1-p) = 0.21$ is the part no forecaster can remove.",
                  width=11.0, color=th.INK_3)
        c2 = note(r"A straight line in $q$. For $p > \tfrac12$ the slope is negative, so the minimum is at $q = 1$.",
                  width=11.0, color=th.BAD)
        col = VGroup(d, c1, d2, c2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        col[2].shift(DOWN * 0.3)
        col[3].shift(DOWN * 0.3)
        self.place(col)
        with self.narrate(
            "Here is the algebra. "
            "If the true chance of a yes is p, and you report q, the expected squared error is p times one minus "
            "q squared, plus one minus p times q squared. "
            "Expand and collect, and it equals q minus p, squared, plus p times one minus p. "
            "The second part does not depend on q. "
            "So the score is smallest when q equals p, and the smallest value, 0.21 for p equal to 0.7, is the part "
            "no forecaster can remove. "
            "For absolute error, the expected score is p plus q times one minus 2p, a straight line in q. "
            "When p exceeds one half, the slope is negative, and the minimum sits at q equal to 1."
        ) as t:
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Expand and collect")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The second part")
            self.play(FadeIn(c1), run_time=0.8)
            t.wait_until("For absolute error")
            self.play(d2.show(0), run_time=1.4)
            t.wait_until("When p exceeds")
            self.play(FadeIn(c2), run_time=0.8)

    def temp_scaling(self):
        self.slide("temperature-scaling", "One parameter repairs overconfidence",
                   book_section="s-measuring-calibration-properly")

        def panel(pts, title, color, ece):
            ax = kit.axes([0.5, 1.0, 0.1], [0.5, 1.0, 0.1], width=3.7, height=3.4)
            xt = ticks_x(ax, [(0.5, "0.5"), (0.75, "0.75"), (1.0, "1")])
            yt = ticks_y(ax, [(0.5, "0.5"), (0.75, "0.75"), (1.0, "1")])
            diag = DashedLine(ax.c2p(0.5, 0.5), ax.c2p(1.0, 1.0), color=th.INK_4, stroke_width=th.STROKE_AXIS)
            dots = VGroup(*[Dot(ax.c2p(c, a), radius=0.09, color=color) for c, a in pts])
            ttl = kit.label(title, size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD)
            ev = kit.math_label(rf"\mathrm{{ECE}} = {ece:.2f}", color=color)
            g = VGroup(ttl, VGroup(ax, xt, yt, diag, dots), ev).arrange(DOWN, buff=0.25)
            g.ax, g.dots = ax, dots
            return g

        before = panel(PTS_BEFORE, "before: τ = 1", th.BAD, ECE_BEFORE)
        after = panel(PTS_AFTER, f"after: τ = {TAU_HAT:.2f}", th.GOOD, ECE_AFTER)
        side = VGroup(
            fm(r"q = \operatorname{softmax}(z / \tau)"),
            note(rf"log loss ${NLL_BEFORE:.2f} \to {NLL_AFTER:.2f}$", width=4.0),
            note(rf"accuracy ${ACC_TEMP:.2f}$, unchanged", width=4.0),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(before, after, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Suppose a classifier is overconfident. "
            "Temperature scaling fixes it with one parameter. "
            "Divide all the logits by a temperature tau, and choose tau by maximum likelihood on held-out data. "
            "I simulated a model whose stated logits are 2.5 times the true ones. "
            f"On 2000 validation points, the fitted tau is {TAU_HAT:.2f}. "
            f"On 5000 fresh points, the log loss falls from {NLL_BEFORE:.2f} to {NLL_AFTER:.2f}. "
            f"The calibration error falls from {ECE_BEFORE:.2f} to {ECE_AFTER:.2f}. "
            f"Accuracy stays at {pct(ACC_TEMP)} per cent, because dividing by a positive number never changes "
            "which logit is largest."
        ) as t:
            self.play(FadeIn(before), run_time=1.0)
            t.wait_until("Temperature scaling fixes")
            self.play(Write(side[0]), run_time=1.2)
            t.wait_until("I simulated a model")
            self.play(FadeIn(after), run_time=1.0)
            t.wait_until("On 5000 fresh")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Accuracy stays")
            self.play(FadeIn(side[2]), run_time=0.7)

    # Honest error bars --------------------------------------------------------

    def paired_intervals(self):
        self.slide("paired-intervals", "Pairing shrinks the error bar", book_section="s-benchmark-variance-pairing-clustering-and-repeated-sampling")
        f1 = fm(r"\operatorname{Var}(D) = \operatorname{Var}(A) + \operatorname{Var}(B) - 2\operatorname{Cov}(A, B)",
                size=th.SIZE_MATH_SMALL - 4)
        f2 = fm(rf"= {VA:.4f} + {VB:.2f} - 2({COV_P:.2f}) = {VD:.4f}", size=th.SIZE_MATH_SMALL - 4)
        left = VGroup(f1, f2).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        ax = kit.axes([-0.04, 0.14, 0.02], [0, 1, 0.5], width=6.6, height=2.4, show_y_axis=False,
                      x_numbers=[0, 0.05, 0.10], decimals=2, x_label=r"\text{gap } B - A")
        zero = kit.vline(ax, 0, 1.0, color=th.INK_3)

        def interval(se, y, color):
            lo, hi = GAP_P - 1.96 * se, GAP_P + 1.96 * se
            ln = Line(ax.c2p(lo, y), ax.c2p(hi, y), color=color, stroke_width=6)
            c1 = Line(ax.c2p(lo, y - 0.08), ax.c2p(lo, y + 0.08), color=color, stroke_width=4)
            c2 = Line(ax.c2p(hi, y - 0.08), ax.c2p(hi, y + 0.08), color=color, stroke_width=4)
            return VGroup(ln, c1, c2)

        iu = interval(SE_UNP, 0.72, th.BAD)
        ip = interval(SE_PAIR, 0.32, self.color)
        lu = kit.label("ignoring the pairing", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(GAP_P, 0.72), UP,
                                                                                         buff=0.12)
        lp = kit.label("paired", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(GAP_P, 0.32), UP, buff=0.12)
        gap = Dot(ax.c2p(GAP_P, 0.52), radius=0.0)
        plot = VGroup(ax, zero, iu, ip, lu, lp)
        cap = kit.prose(rf"$n = 400$: $\mathrm{{SE}} = {SE_UNP:.3f}$ unpaired, ${SE_PAIR:.3f}$ paired.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=None)
        group = VGroup(left, VGroup(plot, cap).arrange(DOWN, buff=0.35)).arrange(DOWN, buff=0.5)
        self.place(group)
        with self.narrate(
            "Next, benchmarks. "
            "The undergraduate lecture compared two models with a paired standard error. "
            "Here is why pairing helps. "
            "Model A answers 55 per cent of 400 questions correctly, and B answers 60. "
            "Both are right on 50 per cent. "
            f"Their covariance is 0.50 minus 0.55 times 0.60, which is {COV_P:.2f}, a correlation of {CORR_P:.2f}. "
            "The variance of the difference is the two variances minus twice the covariance. "
            f"That is 0.2475 plus 0.24 minus 0.34, which is {VD:.4f}. "
            f"Divide by 400 and take the root, and you get {SE_PAIR:.3f}, against {SE_UNP:.3f} if you ignore the "
            "covariance. "
            "Zero sits inside the unpaired interval for the gap, and outside the paired one."
        ) as t:
            self.play(Write(f1), run_time=1.6)
            t.wait_until("Their covariance is")
            self.play(Write(f2), run_time=1.6)
            t.wait_until("Divide by 400")
            self.play(Create(ax), Create(zero), run_time=0.8)
            self.play(Create(iu), FadeIn(lu), FadeIn(cap), run_time=0.8)
            self.play(Create(ip), FadeIn(lp), run_time=0.8)

    def mcnemar(self):
        self.slide("mcnemar", "Only the disagreements matter", book_section="s-benchmark-variance-pairing-clustering-and-repeated-sampling")
        tab = kit.table([["A right", f"${BOTH_RIGHT}$", f"${B_ONLY_A}$"], ["A wrong", f"${C_ONLY_B}$", f"${BOTH_WRONG}$"]],
                        header=["", "B right", "B wrong"], align=["l", "r", "r"], size=th.SIZE_BODY, col_gap=1.0, row_gap=0.4)
        f = fm(rf"\frac{{(c-b)^2}}{{b+c}} = \frac{{20^2}}{{60}} = {MCN:.2f}")
        side = VGroup(
            f,
            note(rf"$\sqrt{{{MCN:.2f}}} = {np.sqrt(MCN):.2f}$, and $p = {MCN_P:.3f}$.", width=5.0),
            note(r"$b$: only $A$ right. $c$: only $B$ right.", width=5.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(tab, side).arrange(RIGHT, buff=1.0)
        self.place(group)
        disc = VGroup(tab.cells[1][2], tab.cells[2][1])
        with self.narrate(
            "Here is the same data as a two by two table. "
            f"Both models get {BOTH_RIGHT} questions right, and both get {BOTH_WRONG} wrong. "
            f"Only A is right on {B_ONLY_A}, and only B is right on {C_ONLY_B}. "
            f"The {BOTH_RIGHT + BOTH_WRONG} questions where they agree say nothing about which model is better. "
            f"Only the {B_ONLY_A + C_ONLY_B} where they disagree do. "
            "Under no difference, each disagreement is a coin flip. "
            f"McNemar's statistic is the difference of the two counts, squared, over their sum: 20 squared over 60, "
            f"which is {MCN:.2f}. "
            f"Its square root, {np.sqrt(MCN):.2f}, is a z-statistic, close to the paired value of "
            f"{GAP_P / SE_PAIR:.2f}. "
            "It is the test from chapter 20, reached from the standard error."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("Both models get")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), run_time=0.9)
            t.wait_until("The 340")
            self.play(FadeIn(kit.mark(VGroup(tab.cells[1][1], tab.cells[2][2]), color=th.RULE)), run_time=0.7)
            t.wait_until("Only the 60")
            self.play(FadeIn(kit.mark(disc)), run_time=0.7)
            t.wait_until("McNemar's statistic")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Its square root")
            self.play(FadeIn(side[1]), FadeIn(side[2]), run_time=0.8)

    def clusters(self):
        self.slide("clusters", "Questions that come in clusters", book_section="s-benchmark-variance-pairing-clustering-and-repeated-sampling")
        grid = VGroup()
        for i in range(8):
            row = VGroup(*[Dot(radius=0.17, color=th.GOOD if GRID8[i, j] else th.BAD) for j in range(M_CL)])
            row.arrange(RIGHT, buff=0.22)
            grid.add(row)
        grid.arrange(DOWN, buff=0.2)
        cap = kit.label("one row per passage, one dot per question", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(grid, cap).arrange(DOWN, buff=0.35)
        f = fm(rf"1 + (m - 1)\rho = 1 + 4(0.3) = {DESIGN:.1f}")
        side = VGroup(
            f,
            note(rf"The standard error is too small by a factor of $\sqrt{{{DESIGN:.1f}}} = {np.sqrt(DESIGN):.2f}$.", width=5.4),
            note(r"$m$ questions per passage, within-passage correlation $\rho$.", width=5.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(left, side).arrange(RIGHT, buff=0.9)
        self.place(group)
        with self.narrate(
            "Many benchmarks ask several questions about one passage. "
            "Here are eight passages with five questions each, green for right and red for wrong. "
            "Questions from the same passage tend to share an outcome. "
            "Some passages are mostly right, and others are mostly wrong. "
            "So the questions are not independent. "
            "If the correlation within a passage is rho, the variance of the average is inflated by one plus m "
            "minus one, times rho, where m is the passage size. "
            f"With five questions per passage and rho of 0.3, that factor is {DESIGN:.1f}. "
            f"The standard error is too small by a factor of the square root of {DESIGN:.1f}, which is {np.sqrt(DESIGN):.2f}. "
            "Survey statisticians call it the design effect."
        ) as t:
            self.play(FadeIn(cap), run_time=0.5)
            t.wait_until("Here are eight")
            self.play(LaggedStart(*[FadeIn(r) for r in grid], lag_ratio=0.2), run_time=2.0)
            t.wait_until("If the correlation")
            self.play(Write(f), run_time=1.4)
            t.wait_until("With five questions")
            self.play(FadeIn(side[1]), FadeIn(side[2]), run_time=0.8)

    def cluster_sim(self):
        self.slide("cluster-sim", "The naive interval undercovers", book_section="s-benchmark-variance-pairing-clustering-and-repeated-sampling")
        edges = np.linspace(-5, 5, 21)
        norm_f = lambda x: stats.norm.pdf(x)

        def panel(z, title, color, cover):
            dens, _ = np.histogram(np.clip(z, -4.99, 4.99), bins=edges, density=True)
            ax = kit.axes([-5, 5, 1], [0, 0.55, 0.1], width=5.6, height=2.8, show_y_axis=False,
                          x_numbers=[-4, -2, 0, 2, 4])
            hist = kit.bars(ax, edges, dens, color=color)
            curve = ax.plot(norm_f, x_range=[-5, 5, 0.05], color=th.INK, stroke_width=3)
            a = kit.vline(ax, -1.96, 0.5, color=th.INK_3)
            b = kit.vline(ax, 1.96, 0.5, color=th.INK_3)
            ttl = kit.label(title, size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD)
            cv = kit.prose(rf"covers the truth ${cover}$\% of the time", size=th.SIZE_SMALL, color=color, width=None)
            g = VGroup(ttl, VGroup(ax, hist, curve, a, b), cv).arrange(DOWN, buff=0.3)
            g.ax, g.hist = ax, hist
            return g

        pn = panel(Z_NAIVE, "independence formula", th.BAD, pct(COV_NAIVE))
        pc = panel(Z_CLUST, "from passage means", self.color, pct(COV_CLUST))
        cap = kit.prose(r"Histograms of $z$ over 10000 simulated benchmarks; black curve: standard normal.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        group = VGroup(VGroup(pn, pc).arrange(RIGHT, buff=0.7), cap).arrange(DOWN, buff=0.4)
        self.place(group)
        with self.narrate(
            "Does it matter? "
            "I simulated 10,000 benchmarks, each with 100 passages of 5 questions, a true accuracy of 60 per cent, "
            "and rho equal to 0.3. "
            "For each, I formed a z-score from the independence formula, and another from the spread of the "
            "passage means. "
            "The first z-scores are too wide, and their histogram spills outside the normal curve. "
            f"Its 95 per cent interval covers the truth {pct(COV_NAIVE)} per cent of the time. "
            f"The passage-based interval covers {pct(COV_CLUST)} per cent. "
            f"The average naive standard error is {SE_NAIVE_MEAN:.3f}. The honest one is {SE_CLUST_MEAN:.3f}."
        ) as t:
            self.play(FadeIn(cap), run_time=0.5)
            t.wait_until("For each, I formed")
            self.play(FadeIn(pn[0]), FadeIn(pc[0]), Create(pn.ax), Create(pc.ax), run_time=0.8)
            t.wait_until("The first z-scores")
            self.play(FadeIn(pn[1][1]), FadeIn(pn[1][2]), FadeIn(pn[1][3]), FadeIn(pn[1][4]), run_time=1.2)
            self.play(FadeIn(pc[1][1]), FadeIn(pc[1][2]), FadeIn(pc[1][3]), FadeIn(pc[1][4]), run_time=1.0)
            t.wait_until("Its 95 per cent")
            self.play(FadeIn(pn[2]), run_time=0.7)
            t.wait_until("The passage-based")
            self.play(FadeIn(pc[2]), run_time=0.7)

    def repeated_formula(self):
        self.slide("repeated-formula", "Sampling each question many times", book_section="s-benchmark-variance-pairing-clustering-and-repeated-sampling")
        f = fm(r"\operatorname{Var}(\hat p) = \frac1n\Big[\operatorname{Var}(p_i) + \frac{\mathbb{E}[p_i(1-p_i)]}{K}\Big]",
               size=th.SIZE_MATH_SMALL - 4)
        unit = 2.6 / (VAR_Q + MEAN_PQ)
        cols = []
        for k in (1, 10, None):
            q = Rectangle(width=1.0, height=VAR_Q * unit, fill_color=self.color, fill_opacity=0.8, stroke_width=0)
            s_part = MEAN_PQ / k if k else 0.0
            parts = [q]
            if s_part > 0:
                s = Rectangle(width=1.0, height=max(s_part * unit, 0.02), fill_color=th.ORANGE, fill_opacity=0.8,
                              stroke_width=0)
                s.next_to(q, UP, buff=0)
                parts.append(s)
            se = se_rep(k) if k else float(np.sqrt(VAR_Q / NQ))
            bar = VGroup(*parts)
            nm = kit.math_label(rf"K = {k}" if k else r"K \to \infty", color=th.INK_2)
            nm.next_to(q, DOWN, buff=0.15)
            val = kit.math_label(rf"\mathrm{{SE}} = {se:.3f}", color=th.INK_3)
            val.move_to([q.get_x(), q.get_bottom()[1] + (VAR_Q + MEAN_PQ) * unit + 0.4, 0])
            cols.append(VGroup(bar, nm, val))
        row = VGroup(*cols).arrange(RIGHT, buff=0.7, aligned_edge=DOWN)
        leg = kit.legend([(r"\operatorname{Var}(p_i)\text{: which questions}", self.color),
                          (r"\text{sampling noise} / K", th.ORANGE)])
        right = VGroup(row, leg).arrange(DOWN, buff=0.5)
        group = VGroup(f, right).arrange(DOWN, buff=0.6)
        self.place(group)
        with self.narrate(
            "Models answer at positive temperature, so asking a question again can give a different answer. "
            "Suppose you sample K times per question. "
            "Let p i be the model's chance of solving question i. "
            "The law of total variance splits the variance of the score into two parts. "
            "One comes from which questions you chose, and it does not shrink as K grows. "
            "The other comes from sampling noise within a question, and it shrinks as one over K. "
            "In this example, the first variance is 0.12, and the second is 0.09 per sample. "
            f"The standard error is {se_rep(1):.3f} at K equal to 1, {se_rep(10):.3f} at K equal to 10, and "
            f"{np.sqrt(VAR_Q / NQ):.3f} at best."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("The law of total")
            self.play(FadeIn(leg), run_time=0.7)
            t.wait_until("One comes from")
            self.play(*[FadeIn(c[0][0]) for c in cols], run_time=0.9)
            t.wait_until("The other comes")
            self.play(*[FadeIn(c[0][1]) for c in cols[:2]], run_time=0.9)
            t.wait_until("In this example")
            self.play(*[FadeIn(c[1]) for c in cols], run_time=0.6)
            t.wait_until("The standard error is")
            self.play(*[FadeIn(c[2]) for c in cols], run_time=0.9)

    def repeated_sim(self):
        self.slide("repeated-sim", "Beyond ten samples, little is gained", book_section="s-benchmark-variance-pairing-clustering-and-repeated-sampling")
        ax = kit.axes([0, 2, 0.5], [0.016, 0.026, 0.002], width=6.8, height=3.7)
        xt = ticks_x(ax, [(np.log10(k), str(k)) for k in K_LIST])
        yt = ticks_y(ax, [(v, f"{v:.3f}") for v in (0.016, 0.020, 0.024)])
        curve = ax.plot(lambda x: se_rep(10**x), x_range=[0, 2, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        dots = dots_at(ax, np.log10(K_LIST), SE_SIM, th.ORANGE, radius=0.1)
        yl = kit.label("standard error of the score", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 0.026), UP, buff=0.15).align_to(ax.c2p(0, 0), LEFT)
        leg = kit.legend([(r"\text{formula}", self.color), (r"\text{simulation}", th.ORANGE)])
        xlab = kit.math_label("K", color=th.INK_3).next_to(xt, DOWN, buff=0.15).align_to(ax.c2p(2, 0.016), RIGHT)
        plot = VGroup(ax, xt, yt, yl, curve, dots, xlab)
        side = VGroup(leg, note(r"$n = 400$, 3000 simulated scores for each $K$.", width=4.2, color=th.INK_3)).arrange(
            DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Does the formula hold? "
            "I simulated it: 400 questions, with the chance of solving each question drawn from a U-shaped "
            "distribution with mean 0.3, so most questions are almost always right or almost always wrong, and 3000 "
            "repetitions for each K. "
            "The curve is the formula. "
            "The dots are the simulated standard errors, and they agree. "
            f"The standard error is {SE_SIM[0]:.3f} at K equal to 1, {SE_SIM[3]:.3f} at K equal to 10, and "
            f"{SE_SIM[4]:.3f} at K equal to 100. "
            "Past about ten samples, extra sampling buys almost nothing. "
            "Only more questions can shrink the first term."
        ) as t:
            self.play(Create(ax), FadeIn(xt), FadeIn(yt), FadeIn(yl), FadeIn(xlab), run_time=0.9)
            t.wait_until("The curve is")
            self.play(Create(curve), FadeIn(leg[0]), run_time=1.4)
            t.wait_until("The dots are")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.2), FadeIn(leg[1]),
                      FadeIn(side[1]), run_time=1.4)
            t.wait_until("Past about ten")
            self.play(FadeIn(kit.mark(VGroup(dots[3], dots[4]))), run_time=0.6)

    def leaderboard(self):
        self.slide("leaderboard", "The best of many is biased upward", book_section="s-benchmark-variance-pairing-clustering-and-repeated-sampling")
        edges = np.arange(0.58, 0.76, 0.01)
        dens, _ = np.histogram(_best, bins=edges, density=True)
        ax = kit.axes([0.58, 0.75, 0.05], [0, dens.max() * 1.2, 5], width=7.6, height=3.6, show_y_axis=False,
                      x_numbers=[0.6, 0.65, 0.7, 0.75], decimals=2, x_label=r"\text{best score of 20}")
        hist = kit.bars(ax, edges, dens, color=self.color)
        top = dens.max() * 1.15
        truth = kit.vline(ax, P_LB, top, color=th.GOOD)
        lt = kit.label("true 0.60", size=th.SIZE_LABEL, color=th.GOOD).next_to(ax.c2p(P_LB, top), UP, buff=0.08).shift(LEFT * 0.5)
        thr = kit.vline(ax, THRESH_LB, top, color=th.BAD)
        lth = kit.label("looks significant", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(THRESH_LB, top), UP, buff=0.08).shift(RIGHT * 0.8)
        side = VGroup(
            note(rf"mean of the best: ${BEST_MEAN:.3f}$", width=4.2),
            note(rf"best looks significant in ${pct(FRAC_LB)}$\% of trials", width=4.2, color=th.BAD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        plot = VGroup(ax, hist, truth, lt, thr, lth)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Leaderboards add a selection problem, the subject of chapter 21. "
            "Suppose 20 variants of a model are equally good, each with a true accuracy of 60 per cent. "
            "You score all 20 on 300 questions, and report the best. "
            "Here are 20,000 repetitions of that. "
            f"The best variant averages {pct(BEST_MEAN)} per cent, five points above the truth. "
            f"In {pct(FRAC_LB)} per cent of repetitions, the best variant looks significantly better than 60 per "
            "cent, by a one-sided test at the 5 per cent level. "
            "The cure is to choose the winner on one set of questions, and to score it on a fresh set."
        ) as t:
            self.play(Create(ax), Create(truth), FadeIn(lt), run_time=0.9)
            t.wait_until("Here are 20,000")
            self.play(FadeIn(hist), run_time=1.4)
            t.wait_until("The best variant averages")
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("In 68")
            self.play(Create(thr), FadeIn(lth), FadeIn(side[1]), run_time=1.0)

    # Worked audit --------------------------------------------------------------

    def audit_claim(self):
        self.slide("audit-claim", "Audit one claim", book_section="s-a-worked-example")

        def card(head, big, color):
            h = kit.label(head, size=th.SIZE_LABEL, color=th.INK_3)
            b = kit.heading(big, size=th.SIZE_HEADING + 8)
            b.set_color(color)
            col = VGroup(h, b).arrange(DOWN, buff=0.25)
            panel = RoundedRectangle(width=3.6, height=col.height + 0.7, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.07), fill_opacity=1, stroke_color=th.RULE,
                                     stroke_width=1.5)
            col.move_to(panel)
            return VGroup(panel, col)

        ca = card("model A", f"{100 * ACC_A:.1f}%", th.INK_2)
        cb = card("model B", f"{100 * ACC_B:.1f}%", self.color)
        cg = card("gap B − A", f"{100 * GAP_W:.1f} points", th.ORANGE)
        row = VGroup(ca, cb, cg).arrange(RIGHT, buff=0.45)
        cap = kit.prose(r"500 questions from 100 passages of 5, scored for both models. One illustrative simulated audit; I chose its random "
            r"seed for a clear story, so other draws read differently.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(row, cap).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Let me audit one claim with all of this. "
            f"A report says model B beats model A: {100 * ACC_B:.1f} per cent against {100 * ACC_A:.1f} per cent, "
            "on 500 questions. "
            "The questions come from 100 passages of five. "
            "I generated this benchmark by simulation, so that questions share difficulty, and passages shape "
            "which model does well. "
            "This is one illustrative audit, and I chose its random seed because the story is clear. "
            f"Across 2000 other simulated audits, the average gap is only {100 * AUDIT_MEAN_GAP:.0f} points, so this "
            "gap is larger than usual. "
            f"The gap is {100 * GAP_W:.1f} points. "
            "There are three standard errors you could put on it: one that ignores everything, one that uses the "
            "pairing, and one that also respects the clusters."
        ) as t:
            self.play(FadeIn(cap), run_time=0.5)
            t.wait_until("A report says")
            self.play(FadeIn(ca), FadeIn(cb), run_time=1.0)
            t.wait_until("The gap is")
            self.play(FadeIn(cg), run_time=0.8)

    def audit_ses(self):
        self.slide("audit-errors", "Three standard errors for one gap", book_section="s-a-worked-example")
        items = [("ignoring everything", SE_W_UNP, th.BAD), ("using the pairing", SE_W_PAIR, th.INK_3),
                 ("pairing and clusters", SE_W_CLUS, self.color)]
        rows = [[name, f"${se:.4f}$", f"${GAP_W / se:.2f}$"] for name, se, _ in items]
        tab = kit.table(rows, header=["standard error", "SE", "$z$"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        lo = GAP_W - 1.96 * SE_W_UNP - 0.01
        ax = kit.axes([-0.04, 0.14, 0.02], [0, 1, 0.5], width=5.6, height=2.0, show_y_axis=False,
                      x_numbers=[0, 0.05, 0.10], decimals=2, x_label=r"\text{gap}")
        zero = kit.vline(ax, 0, 1.0, color=th.INK_3)
        ivs = VGroup()
        for (name, se, color), y in zip(items, (0.8, 0.5, 0.2)):
            a, b = GAP_W - 1.96 * se, GAP_W + 1.96 * se
            ivs.add(VGroup(
                Line(ax.c2p(a, y), ax.c2p(b, y), color=color, stroke_width=6),
                Line(ax.c2p(a, y - 0.07), ax.c2p(a, y + 0.07), color=color, stroke_width=4),
                Line(ax.c2p(b, y - 0.07), ax.c2p(b, y + 0.07), color=color, stroke_width=4),
            ))
        leg = kit.legend([(r"\text{ignoring everything}", th.BAD), (r"\text{using the pairing}", th.INK_3),
                          (r"\text{pairing and clusters}", self.color)])
        plot = VGroup(VGroup(ax, zero, ivs), leg).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(tab, plot).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            f"Ignoring everything, the standard error is {SE_W_UNP:.4f}, and z is {GAP_W / SE_W_UNP:.2f}. "
            "The gap falls short of 1.96. "
            f"Using the pairing, the standard error falls to {SE_W_PAIR:.4f}, and z rises to {GAP_W / SE_W_PAIR:.2f}. "
            "The gap clears 1.96. "
            "But the questions are clustered. "
            f"Compute the standard error from the 100 passage means of the difference, and it rises to "
            f"{SE_W_CLUS:.4f}, with a z of {GAP_W / SE_W_CLUS:.2f}. "
            "The gap still clears 1.96, but by less. "
            "Pairing took out shared difficulty. "
            "Clustering put back some uncertainty that the pairing had ignored. "
            f"That ordering is typical: the passage-based error beat the paired one in {pct(AUDIT_CLUS_UP)} per cent "
            "of the other audits, but how the three compare in any one audit depends on the draw."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), Create(ax), Create(zero), FadeIn(leg),
                      run_time=0.9)
            self.play(FadeIn(VGroup(*tab.cells[1])), Create(ivs[0]), run_time=1.0)
            t.wait_until("Using the pairing")
            self.play(FadeIn(VGroup(*tab.cells[2])), Create(ivs[1]), run_time=1.0)
            t.wait_until("Compute the standard")
            self.play(FadeIn(VGroup(*tab.cells[3])), Create(ivs[2]), run_time=1.0)
            t.wait_until("Pairing took out")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[3]))), run_time=0.6)

    def audit_verdict(self):
        self.slide("audit-report", "What to report", book_section="s-a-worked-example")
        lo, hi = GAP_W - 1.96 * SE_W_CLUS, GAP_W + 1.96 * SE_W_CLUS
        box = kit.callout("result", rf"$B - A = {100 * GAP_W:.1f}$ points, 95\% interval ${100 * lo:.1f}$ to "
                          rf"${100 * hi:.1f}$ points.", "advanced", title="The claim, honestly", width=11.5,
                          size=th.SIZE_BODY)
        rows = kit.bullets([
            r"How many questions, how many passages, and that the comparison is paired and clustered.",
            r"If the model was the best of many variants, how many, and a check on fresh questions.",
            r"For calibration, the number of predictions and the number of bins.",
        ], size=th.SIZE_SMALL, width=11.5, marker_color=self.color)
        col = VGroup(box, rows).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "So what do you report? "
            f"State the gap with the interval that respects the design: {100 * GAP_W:.1f} points, with a 95 per "
            f"cent interval from {100 * lo:.1f} to {100 * hi:.1f} points. "
            "Say how many questions and passages there were, and that the comparison is paired and clustered. "
            "If this was the best of many variants, say how many, and confirm it on fresh questions. "
            "And if you quote a calibration error, give the number of predictions and the number of bins. "
            "Each of these is one habit: ask what the randomness in a number really is, before you quote it."
        ) as t:
            self.play(FadeIn(box), run_time=1.0)
            t.wait_until("Say how many")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("If this was")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And if you quote")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.7)
