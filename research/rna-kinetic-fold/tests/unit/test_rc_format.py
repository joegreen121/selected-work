import numpy as np

from rnakf.data_processing.rc import RcEntry, read_rc, write_rc


def test_rc_roundtrip(tmp_path):
    e = [RcEntry("tx1", "ACGUA", np.array([1, 2, 3, 4, 5]), np.array([10, 20, 30, 40, 50]), 7),
         RcEntry("tx_two", "GGCCAAUU", np.arange(8), np.arange(8) * 3, 11)]
    f = tmp_path / "x.rc"
    write_rc(f, e, total_reads=99)
    got, meta = read_rc(f)
    assert meta["total_reads"] == 99 and meta["version"] == 1 and meta["layout"] == "current"
    assert [g.transcript_id for g in got] == ["tx1", "tx_two"]
    assert got[0].sequence == "ACGUA" and got[1].sequence == "GGCCAAUU"
    assert got[1].counts.tolist() == list(range(8)) and got[0].coverage.tolist() == [10, 20, 30, 40, 50]
    assert got[1].reads == 11


def test_rc_rejects_bad_file(tmp_path):
    f = tmp_path / "bad.rc"
    f.write_bytes(b"not an rc file")
    import pytest
    with pytest.raises(ValueError):
        read_rc(f)


def test_rc_legacy_marker(tmp_path):
    """Legacy layout (GSE95567): entries without per-transcript read count; uint64 total + "[efrtc]" at the end."""
    import struct
    e = [RcEntry("rnpB", "ACGUAC", np.arange(6), np.arange(6) + 10, 5),
         RcEntry("tx2", "GGCC", np.arange(4), np.arange(4) + 1, 2)]
    f = tmp_path / "new.rc"
    write_rc(f, e, total_reads=3)
    b = f.read_bytes()
    # rebuild legacy: drop each entry's 8-byte read count, replace EOF block by total + legacy marker
    out, pos = bytearray(), 0
    for _ in e:
        lid = struct.unpack_from("<I", b, pos)[0]
        n = struct.unpack_from("<I", b, pos + 4 + lid)[0]
        size = 4 + lid + 4 + (n + 1) // 2 + 8 * n
        out += b[pos:pos + size]
        pos += size + 8
    legacy = bytes(out) + struct.pack("<Q", 3) + b"[efrtc]"
    g = tmp_path / "legacy.rc"
    g.write_bytes(legacy)
    got, meta = read_rc(g)
    assert meta["layout"].startswith("legacy(per_tx_reads=False") and meta["total_reads"] == 3
    assert [x.transcript_id for x in got] == ["rnpB", "tx2"] and got[0].coverage.tolist() == list(range(10, 16))
