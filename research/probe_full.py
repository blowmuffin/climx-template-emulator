"""Read only the HDF5 header of one full-res file over HTTP range requests; print layout. No bulk download."""
import fsspec, h5py, time
url = "https://huggingface.co/datasets/isp-uv-es/ClimX/resolve/main/full/NorESM2-MM_r1i1p1f1_with_forcing_train_ssp126.nc"
t=time.time()
f = fsspec.open(url, block_size=2**20, cache_type="readahead").open()
h = h5py.File(f, "r")
for k, v in h.items():
    if hasattr(v, "shape") and len(v.shape) >= 2:
        print(k, v.shape, v.dtype, "chunks", v.chunks, "comp", v.compression, v.compression_opts)
print("read bytes ~", getattr(f, "cache", None) and f.cache.total_requested_bytes, f"{time.time()-t:.0f}s")
