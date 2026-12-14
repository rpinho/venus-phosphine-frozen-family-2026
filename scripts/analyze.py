"""Summarise controls and (if present) target results for one tag, applying FREEZE.md sections 5-6.

Usage: analyze.py <tag>  -> results/<tag>/summary.json, per_config.csv, plots
"""
from __future__ import annotations
import json, os, sys
import numpy as np
import pandas as pd


def _csv(d, name):
    """Plain CSV if present, else the gzipped copy shipped in the release."""
    p = os.path.join(d, name)
    return p if os.path.exists(p) else p + ".gz"


KEYS = ["p", "wfrac", "mode", "fwhm", "ripple", "so2", "coadd"]


def mad_sigma(a):
    a = np.asarray(a, float)
    return 1.4826 * np.median(np.abs(a - np.median(a)))


def main(tag):
    d = os.path.join(os.path.dirname(__file__), "..", "results", tag)
    nul = pd.read_csv(_csv(d, "nulls.csv"))
    inj = pd.read_csv(_csv(d, "inject.csv"))
    rows = []
    for key, g in nul.groupby(KEYS):
        cfg = dict(zip(KEYS, key))
        n = len(g)
        sig = mad_sigma(g["a"]) if n else np.nan
        z_null = -g["a"].values / sig
        zf = g["a"].values / g["a_formal"].values
        r = dict(cfg, N_null=n, sigma_null=sig,
                 fdr_formal_abs3=float(np.mean(np.abs(zf) > 3)) if n else np.nan,
                 fdr_formal_absorb3=float(np.mean(zf < -3)) if n else np.nan,
                 fdr_null_absorb3=float(np.mean(z_null > 3)) if n else np.nan,
                 median_formal=float(np.median(g["a_formal"])) if n else np.nan)
        gi_all = inj
        for k, v in cfg.items():
            gi_all = gi_all[gi_all[k] == v]
        gl = gi_all[gi_all["shape"] == "lor4"] if "shape" in gi_all else gi_all.iloc[0:0]
        for kk, gk in gl.groupby("k"):
            if kk > 0:
                r[f"lor_compl_k{kk}"] = float(np.mean(-gk["a"].values / sig > 3))
                r[f"lor_bias_k{kk}"] = float(np.median(gk["a_minus_null"].values / gk["depth"].values))
        for j, (dd, gk) in enumerate(gl[gl.k == -1].groupby("depth")):
            r[f"lpub{j}_compl"] = float(np.mean(-gk["a"].values / sig > 3))
            r[f"lpub{j}_bias"] = float(np.median(gk["a_minus_null"].values / dd))
        gi = gi_all[gi_all["shape"] == "gauss"] if "shape" in gi_all else gi_all
        for kk, gk in gi.groupby("k"):
            r[f"compl_k{kk}"] = float(np.mean(-gk["a"].values / sig > 3))
            r[f"bias_k{kk}"] = float(np.median(gk["a_minus_null"].values / gk["depth"].values))
        for j, (dd, gk) in enumerate(gi[gi.k == -1].groupby("depth")):
            r[f"pub{j}_depth"] = dd
            r[f"pub{j}_compl"] = float(np.mean(-gk["a"].values / sig > 3))
            r[f"pub{j}_bias"] = float(np.median(gk["a_minus_null"].values / dd))
        r["calibrated"] = n >= 20
        r["passes_controls"] = bool(r["calibrated"] and r.get("compl_k5", 0) >= 0.8 and r["fdr_null_absorb3"] <= 0.02)
        rows.append(r)
    pc = pd.DataFrame(rows)
    n_all = {"jcmt": 1296}.get(tag.split("_")[0], 648)
    summ = dict(tag=tag, n_family=n_all, n_with_nulls=len(pc), n_configs=len(pc), n_calibrated=int(pc.calibrated.sum()),
                n_pass_controls=int(pc.passes_controls.sum()))
    summ["fdr_formal_absorb3_by_p"] = pc.groupby("p").fdr_formal_absorb3.median().round(4).to_dict()
    summ["fdr_formal_abs3_by_p"] = pc.groupby("p").fdr_formal_abs3.median().round(4).to_dict()
    summ["fdr_null_absorb3_by_p"] = pc.groupby("p").fdr_null_absorb3.median().round(4).to_dict()
    summ["sigma_null_by_p"] = pc.groupby("p").sigma_null.median().to_dict()
    summ["inflation_sigma_null_over_formal_by_p"] = (pc.groupby("p").sigma_null.median() / pc.groupby("p").median_formal.median()).round(3).to_dict()
    for kk in [1, 2, 3, 4, 5, 7, 10]:
        if f"compl_k{kk}" in pc:
            summ[f"compl_k{kk}_by_p"] = pc.groupby("p")[f"compl_k{kk}"].median().round(3).to_dict()
            summ[f"bias_k{kk}_by_p"] = pc.groupby("p")[f"bias_k{kk}"].median().round(3).to_dict()
    for j in range(4):
        if f"pub{j}_depth" in pc:
            summ[f"pub{j}"] = dict(depth=float(pc[f"pub{j}_depth"].iloc[0]),
                                  compl_by_p=pc.groupby("p")[f"pub{j}_compl"].median().round(3).to_dict(),
                                  bias_by_p=pc.groupby("p")[f"pub{j}_bias"].median().round(3).to_dict())
    for kk in [1, 2, 3, 4, 5, 7, 10]:
        if f"lor_compl_k{kk}" in pc:
            summ[f"lor_compl_k{kk}_by_p"] = pc.groupby("p")[f"lor_compl_k{kk}"].median().round(3).to_dict()
            summ[f"lor_bias_k{kk}_by_p"] = pc.groupby("p")[f"lor_bias_k{kk}"].median().round(3).to_dict()
    for j in range(4):
        if f"lpub{j}_compl" in pc:
            summ[f"lpub{j}"] = dict(compl_by_p=pc.groupby("p")[f"lpub{j}_compl"].median().round(3).to_dict(),
                                   bias_by_p=pc.groupby("p")[f"lpub{j}_bias"].median().round(3).to_dict())
    tp = os.path.join(d, "target.csv")
    if os.path.exists(tp):
        t = pd.read_csv(tp)
        pc = pc.merge(t, on=KEYS, how="left", suffixes=("", "_t"))
        pc["z_abs"] = -pc["a"] / pc["sigma_null"]
        pc["z_emis_flip"] = -pc["a_emission_flip"] / pc["sigma_null"]
        # empirical p
        pe = []
        for _, r in pc.iterrows():
            g = nul
            for k in KEYS:
                g = g[g[k] == r[k]]
            pe.append((np.sum(g["a"].values <= r["a"]) + 1) / (len(g) + 1))
        pc["p_emp"] = pe
        ok = pc[pc.passes_controls]
        z = ok["z_abs"].values
        frac3 = float(np.mean(z >= 3)) if len(z) else np.nan
        verdict = ("ROBUST DETECTION" if frac3 >= 0.9 and np.median(z) >= 4 else
                   "PROCESSING-DEPENDENT" if frac3 >= 0.1 else "NOT DETECTED")
        summ.update(n_used=len(z), frac_z_ge3=frac3, median_z=float(np.median(z)),
                    z_p05=float(np.percentile(z, 5)), z_p95=float(np.percentile(z, 95)),
                    z_min=float(z.min()), z_max=float(z.max()), verdict=verdict,
                    median_z_by_p=ok.groupby("p").z_abs.median().round(2).to_dict(),
                    frac_ge3_by_p=ok.groupby("p").z_abs.apply(lambda x: float(np.mean(x >= 3))).round(3).to_dict(),
                    median_z_by_so2=ok.groupby("so2").z_abs.median().round(2).to_dict(),
                    median_z_by_mode=ok.groupby("mode").z_abs.median().round(2).to_dict(),
                    median_z_by_fwhm=ok.groupby("fwhm").z_abs.median().round(2).to_dict(),
                    median_z_by_wfrac=ok.groupby("wfrac").z_abs.median().round(2).to_dict(),
                    median_z_by_ripple=ok.groupby("ripple").z_abs.median().round(2).to_dict(),
                    median_z_by_coadd=ok.groupby("coadd").z_abs.median().round(2).to_dict(),
                    median_depth=float(np.median(ok["a"])),
                    median_emission_flip_z=float(np.median(ok["z_emis_flip"])),
                    min_p_emp=float(ok.p_emp.min()), median_p_emp=float(ok.p_emp.median()))
        # upper limit (FREEZE 6): smallest k with completeness >= 0.95, x sigma_null, median over configs
        ul = []
        for _, r in ok.iterrows():
            ks = [kk for kk in [1, 2, 3, 4, 5, 7, 10] if r.get(f"lor_compl_k{kk}", 0) >= 0.95]
            ul.append(min(ks) * r["sigma_null"] if ks else np.nan)
        summ["depth_ul95_median_lor4_peak"] = float(np.nanmedian(ul)) if len(ul) else np.nan
    pc.to_csv(os.path.join(d, "per_config.csv"), index=False)
    json.dump(summ, open(os.path.join(d, "summary.json"), "w"), indent=1, default=str)
    print(json.dumps(summ, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1])
