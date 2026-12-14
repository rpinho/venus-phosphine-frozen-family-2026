"""Download JCMT S16BP007 artifacts listed in data/jcmt/artifacts_query.csv.

June 2017 (MJD 57913-57921) -> data/jcmt/raw (raw .sdf) and data/jcmt/products (reduced/rsp FITS).
April/May 2017 (same project, same setup) -> data/jcmt/extra_2017AprMay/{raw,products}.
Preview/thumbnail PNGs are deliberately NOT downloaded (they plot the blinded PH3 window).
Verifies MD5 against CAOM contentChecksum; writes data/jcmt/MANIFEST.tsv.
"""
import csv, hashlib, os, sys, time
import requests
from astropy.table import Table

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "jcmt"))
BASE = "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/raven/files/"
t = Table.read(os.path.join(ROOT, "artifacts_query.csv"))
seen, rows = set(), []
for r in t:
    uri = str(r["uri"])
    if uri in seen or str(r["productType"]) in ("preview", "thumbnail"):
        continue
    seen.add(uri)
    fn = uri.split("/")[-1]
    june = 57913 <= float(r["time_bounds_lower"]) < 57921
    sub = "" if june else "extra_2017AprMay"
    kind = "raw" if fn.endswith(".sdf") else "products"
    dest = os.path.join(ROOT, sub, kind, fn)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    url = BASE + uri
    want = str(r["contentChecksum"]).replace("md5:", "")
    if not (os.path.exists(dest) and hashlib.md5(open(dest, "rb").read()).hexdigest() == want):
        for attempt in range(4):
            try:
                with requests.get(url, stream=True, timeout=120) as resp:
                    resp.raise_for_status()
                    with open(dest + ".part", "wb") as f:
                        for chunk in resp.iter_content(1 << 20):
                            f.write(chunk)
                os.replace(dest + ".part", dest)
                break
            except Exception as e:
                print("retry", fn, e, file=sys.stderr); time.sleep(5)
    md5 = hashlib.md5(open(dest, "rb").read()).hexdigest()
    rows.append(dict(relpath=os.path.relpath(dest, ROOT), size_bytes=os.path.getsize(dest), md5=md5,
                     md5_ok=(md5 == want), observationID=r["observationID"], productID=r["productID"],
                     productType=r["productType"], mjd_start=r["time_bounds_lower"], uri=uri, url=url))
    print(rows[-1]["relpath"], rows[-1]["size_bytes"], rows[-1]["md5_ok"])
rows.sort(key=lambda d: d["relpath"])
with open(os.path.join(ROOT, "MANIFEST.tsv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t"); w.writeheader(); w.writerows(rows)
print(len(rows), "files;", sum(r["size_bytes"] for r in rows) / 1e6, "MB; all md5 ok:", all(r["md5_ok"] for r in rows))
