import glob, json, os, sys
new, old = (open(os.path.expanduser(f"~/vl-scratch/crypto/{x}.dir")).read().strip() + "/kinds/crypto/build/v2" for x in ("alignnew", "aligntest"))
joint = os.path.expanduser("~/vl-scratch/update/first-crypto/host/m/tree/kinds/crypto/build/v2")
sha2 = os.path.expanduser("~/vl-scratch/update/amosnier-sha-2/host/m/tree/kinds/crypto/build/v2")
def im(r, b): return {(i["adapter"], i["place"]): i for f in glob.glob(f"{r}/{b}/bundle*.json") for i in json.load(open(f))["images"]}
tot = 0
for b in ("nrf5340", "rp2350", "samd20", "stm32g0b1", "stm32g474", "stm32h723"):
    n, o, j, s = im(new, b), im(old, b), im(joint, b), im(sha2, b)
    tot += len(n)
    eq = lambda x: f"{sum(n[k]['image_sha256'] == x[k]['image_sha256'] for k in x)} of {len(x)}"
    bs = {f: json.load(open(f"{new}/{b}/{f}"))["bundle_sha256"] == json.load(open(f"{old}/{b}/{f}"))["bundle_sha256"] for f in map(os.path.basename, glob.glob(f"{new}/{b}/bundle*.json"))}
    print(b, len(n), "pass; image bytes equal to the extent run", eq(o), "| stopped joint build", eq(j), "| sha-2's own tree", eq(s), "| ELF equal", sum(n[k]["sha256"] == o[k]["sha256"] for k in o), "| bundles equal", sum(bs.values()), "of", len(bs))
    ds = {}
    for (a, p), i in sorted(n.items()):
        if i["data_slack"]: ds.setdefault(a, []).append((p, i["data_slack"], i["data_align"]))
    print("   place_slack max", max(i["place_slack"] for i in n.values()), "| data_slack in", len(ds), "configurations,", sum(map(len, ds.values())), "images")
    for a, v in ds.items(): print("     ", a.replace("adapter_wolfssl_", ""), "boundary", {x[2] for x in v}, "displacement by placement", {p: d for p, d, _ in v})
print("total", tot)
