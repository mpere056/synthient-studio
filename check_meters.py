"""Synthetic checks for the read-only transcription meters."""
import numpy as np

from band_meter import measure, regions
from finish import SR
from pitch_meter import peaks


def main():
    tone = np.sin(2 * np.pi * 440 * np.arange(SR) / SR)
    stereo = np.column_stack((tone, tone))
    hz, note, cents, db = peaks(stereo, count=1)[0]
    assert abs(hz - 440) < .01 and note == "A4" and cents == 0
    assert abs(db) < .01
    assert peaks(np.zeros_like(stereo)) == []

    bands = list(regions(midi=[69]))
    rows = list(measure(stereo, bands, window=.4, step=.2))
    np.testing.assert_allclose([t for t, _ in rows], [.2, .4, .6, .8])
    np.testing.assert_allclose([v[0] for _, v in rows], -3.0103, atol=.01)

    tilted = np.column_stack((tone, .5 * tone))
    for metric, expected in [("balance", -6.0206), ("width", -9.5424)]:
        _, values = next(measure(tilted, list(regions(edges=[400, 480])), metric=metric))
        np.testing.assert_allclose(values, [expected], atol=.01)
        _, silent = next(measure(np.zeros_like(stereo), bands, metric=metric))
        assert silent[0] == 0
    print("Pitch, level, timing, stereo balance, width and silence checks passed.")


if __name__ == "__main__":
    main()
