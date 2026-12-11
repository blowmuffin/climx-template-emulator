"""Build the Kaggle kernel folders from the body files (run: python kernels/make.py).
Kernels are private; ids ayushkasare/climx-store-a, -b, -c (build v16: store("C"), the years 1850-1960)."""
import json
import pathlib

HERE = pathlib.Path(__file__).parent
SHA = {"hist2": "0003d7a78aa448bb16a48d08cef070c71e9041c895dcf195868fb36d6603ea8f",
       "ssp126": "da8457ab9f8f9a8985d9ce36cac153808e13a7f5bf41df85b3ad600240a66f68",
       "ssp370": "db463aa28186a65cae0f81aaf55e807db334bc33e7372ab7a5fdbb0e30584bca",
       "ssp585": "c0417f4f31d9a85e90971bb2f9357d4bd783ae31a410934af3284ec09a88fc89"}
MIRROR = "dtdoww/climx-full-resolution-data"


def meta(slug, title, code, datasets=(), kernels=(), gpu=False):
    return {"id": f"ayushkasare/{slug}", "title": title, "code_file": code, "language": "python",
            "kernel_type": "script", "is_private": True, "enable_gpu": gpu, "enable_internet": True,
            "dataset_sources": list(datasets), "competition_sources": ["climx-main-track"],
            "kernel_sources": list(kernels)}


def store(part):
    body = (HERE / "store_body.py").read_text(encoding="utf-8")
    for k, v in SHA.items():
        body = body.replace(f"__SHA_{k}__", v)
    d = HERE / f"store_{part.lower()}"
    d.mkdir(exist_ok=True)
    (d / f"climx_store_{part.lower()}.py").write_text(f'PART = "{part}"\n' + body, encoding="utf-8", newline="\n")
    (d / "kernel-metadata.json").write_text(json.dumps(
        meta(f"climx-store-{part.lower()}", f"climx-store-{part.lower()}", f"climx_store_{part.lower()}.py", [MIRROR]), indent=1))


def emu(slug, cfg, gpu=True, body="emu_body.py", extra=(), store_c=False):
    """Emulator kernel: embeds src/*.py and cache/annual.npz, reads the two store kernels' outputs
    (store_c=True: also climx-store-c, the historical years 1850-1960 of build v16, for cfg hist_from)."""
    import base64
    root = HERE.parent
    emb = {n: base64.b64encode((root / "src" / n).read_bytes()).decode() for n in
           ("fastidx.py", "core.py", "driver.py", "native.py", "pipeline.py") + tuple(extra)}
    emb["annual.npz"] = base64.b64encode((root / "cache" / "annual.npz").read_bytes()).decode()
    body = (HERE / body).read_text(encoding="utf-8")
    d = HERE / slug.replace("-", "_")
    d.mkdir(exist_ok=True)
    code = slug.replace("-", "_") + ".py"
    (d / code).write_text(f"CFG = {cfg!r}\nEMBED = {emb!r}\n" + body, encoding="utf-8", newline="\n")
    stores = ["ayushkasare/climx-store-a", "ayushkasare/climx-store-b"] + (["ayushkasare/climx-store-c"] if store_c else [])
    (d / "kernel-metadata.json").write_text(json.dumps(meta(slug, slug, code, kernels=stores, gpu=gpu), indent=1))
    return d


def audit(slug, part, opt):
    """Read-only data audit (plans/AUDIT_full.md): research/audit_full.py (above its LOCAL CLI marker) + audit_body.py,
    on the full-resolution mirror; the competition's lite files are attached for section D."""
    root = HERE.parent
    lib = (root / "research" / "audit_full.py").read_text(encoding="utf-8").split("# === LOCAL CLI ===")[0]
    body = (HERE / "audit_body.py").read_text(encoding="utf-8")
    d = HERE / slug.replace("-", "_")
    d.mkdir(exist_ok=True)
    code = slug.replace("-", "_") + ".py"
    (d / code).write_text(f"PART = {part!r}\nOPT = {opt!r}\n" + lib + body, encoding="utf-8", newline="\n")
    (d / "kernel-metadata.json").write_text(json.dumps(meta(slug, slug, code, [MIRROR]), indent=1))
    return d


if __name__ == "__main__":
    store("A"); store("B")
    print("built", [p.name for p in HERE.iterdir() if p.is_dir()])
