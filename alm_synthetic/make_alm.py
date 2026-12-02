import numpy as np, csv
rng = np.random.default_rng(560)
J = 100

# latent "cognitive intensity" of an occupation
z = rng.normal(0, 1, J)

# --- the five DOT-style task measures, each on a DELIBERATELY DIFFERENT raw scale ---
# NRA  GED-MATH proxy            integer 1..6
# NRI  DCP proxy                 percent of time, 0..100
# RC   STS proxy                 share, 0..1
# RM   FINGDEX proxy             integer 1..5
# NRM  EYEHAND proxy             index 0..10
NRA = np.clip(np.round(3.2 + 0.9*z + rng.normal(0,.5,J)), 1, 6)
NRI = np.clip(np.round(45 + 18*z + rng.normal(0,8,J), 1), 0, 100)
RC  = np.clip(np.round(0.55 - 0.15*z + rng.normal(0,.08,J), 2), 0, 1)
RM  = np.clip(np.round(3.1 - 0.8*z + rng.normal(0,.5,J)), 1, 5)
NRM = np.clip(np.round(5.0 - 0.6*z + rng.normal(0,1.2,J), 1), 0, 10)

# --- employment weights: 1970 tilts toward cognitive-intensive occupations ---
base = rng.gamma(2.0, 1.0, J)
e60 = base/base.sum()
tilt = np.exp(0.55*z)                 # extensive-margin shift
e70 = base*tilt; e70 = e70/e70.sum()

occ = [f"OCC{i+1:03d}" for i in range(J)]
with open("alm_synthetic.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["occ","NRA_gedmath_1_6","NRI_dcp_0_100","RC_sts_0_1","RM_fingdex_1_5",
                "NRM_eyehand_0_10","emp_share_1960","emp_share_1970"])
    for i in range(J):
        w.writerow([occ[i], int(NRA[i]), NRI[i], RC[i], int(RM[i]), NRM[i],
                    round(e60[i],6), round(e70[i],6)])
print("wrote alm_synthetic.csv")

VARS = {"NRA":NRA,"NRI":NRI,"RC":RC,"RM":RM,"NRM":NRM}
print("\n=== STEP 1: raw scores live on five different scales ===")
print(f"{'variable':<6}{'scale':>12}{'min':>8}{'max':>8}{'mean 1960':>12}{'mean 1970':>12}")
scales = {"NRA":"1-6 int","NRI":"0-100 %","RC":"0-1 share","RM":"1-5 int","NRM":"0-10 index"}
for k,v in VARS.items():
    print(f"{k:<6}{scales[k]:>12}{v.min():>8.2f}{v.max():>8.2f}{(v*e60).sum():>12.3f}{(v*e70).sum():>12.3f}")

def pct_1960(x, w60):
    o = np.argsort(x, kind="mergesort")
    cum = 0.0; p = np.empty_like(x, dtype=float)
    for i in o:
        p[i] = (cum + w60[i]/2)*100
        cum += w60[i]
    return p

print("\n=== STEP 2: convert to percentiles of the 1960 distribution ===")
print(f"{'variable':<6}{'mean pctile 1960':>20}{'mean pctile 1970':>20}{'change':>10}")
P = {}
for k,v in VARS.items():
    p = pct_1960(v, e60); P[k]=p
    m60, m70 = (p*e60).sum(), (p*e70).sum()
    print(f"{k:<6}{m60:>20.4f}{m70:>20.2f}{m70-m60:>+10.2f}")

print("\n=== a few occupations, raw vs percentile ===")
print(f"{'occ':<8}{'NRA':>5}{'NRI':>7}{'RC':>6}{'RM':>5}{'NRM':>6}   |{'NRA':>6}{'NRI':>6}{'RC':>6}{'RM':>6}{'NRM':>6}")
for i in [int(np.argmin(z)), 3, 17, 42, int(np.argmax(z))]:
    print(f"{occ[i]:<8}{NRA[i]:>5.0f}{NRI[i]:>7.1f}{RC[i]:>6.2f}{RM[i]:>5.0f}{NRM[i]:>6.1f}   |"
          f"{P['NRA'][i]:>6.1f}{P['NRI'][i]:>6.1f}{P['RC'][i]:>6.1f}{P['RM'][i]:>6.1f}{P['NRM'][i]:>6.1f}")
np.save("P.npy", np.array([P[k] for k in VARS]))
