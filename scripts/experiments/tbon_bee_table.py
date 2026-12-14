"""Write the bee / no-bee flag of every TBON piece from the archive's own table (TBON.h5) to a
small CSV that tbon_feats.py reads.

    python -I tbon_bee_table.py OUT_CSV

TBON.h5 is a pandas HDF store ("fixed" format). It is read here with h5py alone, without pandas'
HDF reader: the integer block (bee presence, queen presence, hive number) is a plain array, and
the text block (file paths) is a pickled numpy object array, which is opened with an unpickler
that refuses every class except numpy's own array rebuilders. A downloaded file is never given
to an unrestricted unpickler (rule 42). Needs h5py, which the project environment does not have;
here the Anaconda Python runs it. Columns kept: the piece's file name inside the archive and
"bee presence" (1 = bee sound, 0 = annotated as no bee: "chemin" nobee). The queen label still
comes from the file name, as in tbon_feats.py.
"""
import io, os, pickle, sys, tempfile, zipfile
from pathlib import Path

import h5py
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ALLOWED = {("numpy.core.multiarray", "_reconstruct"), ("numpy._core.multiarray", "_reconstruct"),
           ("numpy", "ndarray"), ("numpy", "dtype")}


class ArraysOnly(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) not in ALLOWED:
            raise pickle.UnpicklingError(f"refused: {module}.{name}")
        return super().find_class(module, name)


def main(out: str) -> None:
    z = zipfile.ZipFile(ROOT / "data/raw/beetogether/beetogether.zip")
    d = tempfile.mkdtemp(dir=ROOT / "data/tmp")
    p = os.path.join(d, "TBON.h5")
    try:
        Path(p).write_bytes(z.read("TBON.h5"))
        with h5py.File(p, "r") as f:
            g = f["bee_audio"]
            ints = [x.decode() for x in g["block0_items"][:]]
            texts = [x.decode() for x in g["block1_items"][:]]
            values = g["block0_values"][:]
            blob = g["block1_values"][0].tobytes()
    finally:
        os.remove(p); os.rmdir(d)
    obj = ArraysOnly(io.BytesIO(blob)).load()
    obj = obj if obj.shape[0] == len(values) else obj.T
    assert obj.shape == (len(values), len(texts)), obj.shape
    path = obj[:, texts.index("file path")]
    bee = values[:, ints.index("bee presence")].astype(int)
    names = np.array([str(s).split("/")[-1] for s in path])
    assert len(set(names)) == len(names) and set(bee) <= {0, 1}
    with open(out, "w", encoding="utf-8", newline="") as fh:
        fh.write("name,bee\n")
        for n, b in zip(names, bee):
            assert "," not in n and "\n" not in n
            fh.write(f"{n},{b}\n")
    print(f"{len(names)} pieces, {int((bee == 0).sum())} marked no bee -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
