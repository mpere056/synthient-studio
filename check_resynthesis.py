"""Exercise the analysis and render paths on an original test signal."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from resynthesis import trace, synthesize, S

with TemporaryDirectory() as folder:
    t = np.arange(11357)/S
    x = np.column_stack([.15*np.sin(t*2*np.pi*f) for f in (220, 330)])
    for mode in ("Music", "Drums", "FX"):
        path = Path(folder)/(mode+".npz")
        trace(x, mode, path)
        y = synthesize(path)
        assert y.shape == x.shape and np.isfinite(y).all()
        assert np.array_equal(y, synthesize(path))
        assert not np.array_equal(y, synthesize(path, seed=100))
        assert .04 < np.sqrt(np.mean(y*y)) < .2
    print("PASS: stereo resynthesis, three modes, duration and deterministic recall")
