from protocol import *
# Run from the repository root; archived evidence remains in results/.
import matplotlib
matplotlib.use('Agg')
# Deterministic example under the actual system modulus
a_demo = np.array([-2, Q//2], dtype=np.int64)
e_demo = np.array([1, 1], dtype=np.int64)
b_demo = center(a_demo + 2*e_demo)
w_demo = cha(a_demo)
sigma_a = mod2(a_demo, w_demo)
sigma_b = mod2(b_demo, w_demo)
print("a =", a_demo, "b =", b_demo, "e =", e_demo)
print("Cha(a) =", w_demo)
print("Mod2(a,w) =", sigma_a)
print("Mod2(b,w) =", sigma_b)
assert np.array_equal(sigma_a, sigma_b)

# Random polynomial trials: strict bound |e| < q/8
bound = (Q-1)//8
rec_success = 0
for _ in range(100):
    aa = rng.integers(-Q//2+1, Q//2+1, N, dtype=np.int64)
    ee = rng.integers(-bound, bound+1, N, dtype=np.int64)
    bb = center(aa + 2*ee)
    ww = cha(aa)
    rec_success += int(np.array_equal(mod2(aa,ww), mod2(bb,ww)))
print(f"Random reconciliation: {rec_success}/100")

# Exhaustive over all centered a for selected errors
aa = np.arange(-(Q//2), Q//2+1, dtype=np.int64)
ww = cha(aa)
for err in [-bound,-bound+1,-1,0,1,bound-1,bound]:
    mismatches = np.count_nonzero(mod2(aa,ww) != mod2(center(aa+2*err),ww))
    print(f"e={err}: {mismatches} mismatches / {Q} coefficients")

demo = run()
for name, left, right in [
    ("SD–GWN", demo["sd_gw_key"], demo["gw_key"]),
    ("SD–DU", demo["sd_du_key"], demo["du_key"])
]:
    print(f"\n{name}")
    print("SD key:  ", left)
    print("Peer key:", right)
    print("Match:", left == right)
    assert left == right

import csv, statistics
from cryptography.exceptions import InvalidTag
rows=[]
for i in range(100):
    try:
        r=run(); rows.append(dict(trial=i,success=1,**{k:v for k,v in r.items() if k.endswith('_ms')},error=''))
    except (ValueError,InvalidTag) as e: rows.append(dict(trial=i,success=0,error=str(e)))
print('Successful sessions:',sum(r['success'] for r in rows),'/ 100')
for k in ('registration_ms','authentication_ms','aes_ms'):
    vals=[r[k] for r in rows if r['success']]; print(k,statistics.mean(vals) if vals else 'N/A')
expected_rejections = {'expired':'timestamp', 'beta':'beta', 'password':'login', 'ciphertext':'InvalidTag'}
negative_results = []
for case, expected in expected_rejections.items():
    try:
        run(case)
        observed = 'ACCEPT'
    except InvalidTag:
        observed = 'InvalidTag'
    except ValueError as exc:
        observed = str(exc)
    passed = observed == expected
    negative_results.append(dict(case=case, expected=expected, observed=observed, passed=passed))
    print(case, 'PASS' if passed else 'FAIL', 'expected:', expected, 'observed:', observed)
with open('negative_tests.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['case','expected','observed','passed'])
    w.writeheader(); w.writerows(negative_results)
if not all(r['passed'] for r in negative_results):
    raise AssertionError('At least one negative test did not reach the intended rejection')
with open('results.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['trial','success','registration_ms','authentication_ms','aes_ms','error','setup_ms','SD_registration_ms','GWN_registration_ms','DU_registration_ms','SD_authentication_ms','GWN_authentication_ms','DU_authentication_ms']); w.writeheader(); w.writerows(rows)

import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv("results.csv")
cols = ["registration_ms","authentication_ms","aes_ms"]
values = df.loc[df.success==1,cols].mean()
if values.isna().any():
    raise RuntimeError("No successful trials to plot.")
labels = ["Setup and\nRegistration","Authentication","AES-256-GCM\nData Transfer"]
fig,ax = plt.subplots(figsize=(8,5))
bars = ax.bar(labels,values,color=["#4472C4","#ED7D31","#70AD47"],width=.55)
ax.bar_label(bars,fmt="%.4f",padding=5)
ax.set_title("Execution Time of 3PA-RingLWE (Local Python)")
ax.set_ylabel("Mean Execution Time (ms)")
ax.set_ylim(0,max(values)*1.2)
ax.grid(axis="y",linestyle="--",alpha=.3)
ax.set_axisbelow(True)
plt.tight_layout()
plt.savefig("timing.png",dpi=300,bbox_inches="tight")
plt.close()

import pandas as pd
import matplotlib.pyplot as plt
# Use the same trials as the overall timing experiment.
all_trials = pd.read_csv("results.csv")
detail = all_trials.loc[all_trials.success==1].copy()
failures = all_trials.loc[all_trials.success==0,["trial","error"]]
print("Successful sessions:",len(detail),"/",len(all_trials))
print("Failed sessions:",len(failures))
if detail.empty:
    raise RuntimeError("No successful trial; inspect failures.")
detail.to_csv("entity_timing.csv",index=False)
failures.to_csv("entity_failures.csv",index=False)
print("TA initialization mean (ms):",detail["setup_ms"].mean())
roles = ["SD","GWN","DU"]
summary = pd.DataFrame({
    "Registration":[detail[r+"_registration_ms"].mean() for r in roles],
    "Authentication":[detail[r+"_authentication_ms"].mean() for r in roles]
},index=roles)
print(summary)
ax = summary.plot.bar(figsize=(8,5),rot=0,color=["#4472C4","#ED7D31"])
for group in ax.containers:
    ax.bar_label(group,fmt="%.3f",padding=3)
ax.set_title("Per-Entity Computation Time (Local Python)")
ax.set_ylabel("Mean Execution Time (ms)")
ax.set_ylim(0,summary.to_numpy().max()*1.22)
ax.grid(axis="y",linestyle="--",alpha=.3)
ax.set_axisbelow(True)
plt.tight_layout()
plt.savefig("entity_timing.png",dpi=300,bbox_inches="tight")
plt.close()
summary.to_csv("entity_summary.csv")
