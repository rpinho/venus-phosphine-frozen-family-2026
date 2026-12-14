"""Minimal pure-Python, read-only reader for Starlink HDS version 3/4 container files (.sdf).

Written from the on-disk layout in the Starlink HDS-v4 C sources (rec1_unpack_rcl.c,
rec_locate_data.c, dat1_unpack_crv.c, dat1_unpack_srv.c, dat1_unpack_odl.c,
dat1_unpack_type.c). No Starlink installation needed. HDS v5 files are HDF5 (use h5py).

Layout summary
  * File = 512-byte blocks, block N at byte (N-1)*512. Block 1 = Header Control Block
    (stamp 'SDS' = 5456979, byte 3 = file version 3 or 4).
  * Logical record blocks: 2-byte chip bitmap + 15 chips x 34 bytes. A record ID (RID) is
    (block, chip). A record = Record Control Label (19 bytes extended / 10 old) +
    static domain (slen bytes) + dynamic domain (dlen bytes). If the RCL 'chain' flag is
    set, the dynamic domain holds an 8/4-byte block number of a contiguous frame instead.
  * Record classes: 1 container, 2 structure, 3 component, 4 primitive.
      container (block 2 chip 0): dynamic domain = one CRV element (top name + RID)
      structure/primitive: static domain = ODL (15-char type, 1-byte naxes, dims 4 or 8 bytes)
      structure: dynamic = SRV vector, one RID per cell, each pointing to a component record
      component: static = ncomp (4 bytes) ; dynamic = CRV vector (15-char name + RID)
      primitive: dynamic = raw data, encoded per the packed type '__' + len + dtype + fmt + order.
"""
import mmap
import numpy as np

SZBLK, SZCBM, SZCHIP = 512, 2, 34
STAMP = 5456979
_DT = {0: "i1", 1: "S", 2: "f8", 3: "i4", 4: "i4", 5: "f4", 6: "u1", 7: "u2", 8: "i2", 9: "i8"}
_TNAME = {0: "_BYTE", 1: "_CHAR", 2: "_DOUBLE", 3: "_INTEGER", 4: "_LOGICAL", 5: "_REAL",
          6: "_UBYTE", 7: "_UWORD", 8: "_WORD", 9: "_INT64"}


def _le(b):
    return int.from_bytes(bytes(b), "little")


class HDSFile:
    def __init__(self, path):
        self._f = open(path, "rb")
        self.buf = mmap.mmap(self._f.fileno(), 0, access=mmap.ACCESS_READ)
        h = self.buf[0:SZBLK]
        if _le(h[0:3]) != STAMP:
            raise ValueError("not an HDS v3/v4 file (HDS v5 files are HDF5)")
        self.version = h[3]
        self.ext = self.version >= 4
        # container record at (2,0): dynamic domain = one CRV element (name + RID of top object)
        e = self.dynamic((2, 0))
        nm = bytes(e[0:15]).rstrip(b" \x00").decode("ascii")
        rid = (_le(e[16:23]), e[23]) if self.ext else \
            (((e[18] & 0xF) << 16) | (e[17] << 8) | e[16], (e[18] >> 4) & 0xF)
        self.top = HDSObject(self, rid, nm)

    def close(self):
        self.buf.close(); self._f.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    # record layer -------------------------------------------------------
    def rcl(self, rid):
        bloc, chip = rid
        off = (bloc - 1) * SZBLK + SZCBM + chip * SZCHIP
        p = self.buf[off:off + 19]
        r = dict(active=p[3] & 1, extended=(p[3] >> 3) & 1, size=p[4] & 0xF,
                 cls=(p[4] >> 4) & 7, chain=(p[4] >> 7) & 1, slen=p[5])
        if r["extended"]:
            r["dlen"] = _le(p[6:14])
            r["parent"] = ((p[1] << 8 | p[0]) | (_le(p[14:19]) << 16), p[2] & 0xF)
            r["szrcl"] = 19
        else:
            r["dlen"] = _le(p[6:10])
            r["parent"] = (((p[2] & 0xF) << 16) | (p[1] << 8) | p[0], (p[2] >> 4) & 0xF)
            r["szrcl"] = 10
        r["sdom"] = off + r["szrcl"]
        r["ddom"] = r["sdom"] + r["slen"]
        return r

    def static(self, rid):
        r = self.rcl(rid)
        return self.buf[r["sdom"]:r["sdom"] + r["slen"]]

    def dyn_offset(self, rid):
        """(byte offset in file, length) of a record's dynamic domain."""
        r = self.rcl(rid)
        if not r["chain"]:
            return r["ddom"], r["dlen"]
        n = 8 if r["extended"] else 4
        bloc = _le(self.buf[r["ddom"]:r["ddom"] + n])
        return (bloc - 1) * SZBLK, r["dlen"]

    def dynamic(self, rid):
        o, n = self.dyn_offset(rid)
        return self.buf[o:o + n]

    def srv(self, b, i):
        if self.ext:
            e = b[8 * i:8 * i + 8]
            return (_le(e[0:7]), e[7])
        e = b[4 * i:4 * i + 4]
        return (((e[2] & 0xF) << 16) | (e[1] << 8) | e[0], (e[2] >> 4) & 0xF)


class HDSObject:
    def __init__(self, f, rid, name):
        self.f, self.rid, self.name = f, rid, name
        r = f.rcl(rid)
        self.cls = r["cls"]
        if self.cls in (2, 4):
            s = f.static(rid)
            self._ptype = bytes(s[0:15])
            naxes = s[15]
            dsz = (len(s) - 16) // naxes if naxes else 4
            self.shape = tuple(_le(s[16 + i * dsz:16 + (i + 1) * dsz]) for i in range(naxes))
            self.is_struct = self._ptype[0:1] != b"_"
            self.type = self._decode_type()

    def _decode_type(self):
        t = self._ptype
        if self.is_struct:
            return t.rstrip(b" \x00").decode("ascii", "replace")
        if t[1:2] == b"_":  # packed: '__' len(2) dtype fmt order
            self._len = t[2] | (t[3] << 8)
            self._dtype, self._fmt, self._order = t[4], t[5], t[6]
            if self._fmt in (0x20, 0x30):
                raise NotImplementedError("VAX float format")
            return _TNAME[self._dtype] + (f"*{self._len}" if self._dtype == 1 else "")
        raise NotImplementedError("old-style primitive type " + repr(t))

    # navigation ---------------------------------------------------------
    def _cells(self):
        """Component records of a structure (one per cell)."""
        return [self.f.srv(self.f.dynamic(self.rid), i) for i in range(int(np.prod(self.shape or (1,))))]

    def components(self, cell=0):
        if not self.is_struct:
            raise TypeError("primitive has no components")
        crid = self._cells()[cell]
        if crid == (0, 0):
            return {}
        ncomp = _le(self.f.static(crid)[0:4])
        crv = self.f.dynamic(crid)
        sz = 24 if self.f.ext else 20
        out = {}
        for i in range(ncomp):
            e = crv[i * sz:(i + 1) * sz]
            nm = bytes(e[0:15]).rstrip(b" \x00").decode("ascii")
            if self.f.ext:
                rid = (_le(e[16:23]), e[23])
            else:
                rid = (((e[18] & 0xF) << 16) | (e[17] << 8) | e[16], (e[18] >> 4) & 0xF)
            out[nm] = HDSObject(self.f, rid, nm)
        return out

    def __getitem__(self, path):
        o = self
        for part in path.strip(".").split("."):
            cell = 0
            if "(" in part:
                part, idx = part.rstrip(")").split("(")
                cell = int(idx) - 1
            o = o.components(cell)[part.upper()]
        return o

    def keys(self):
        return list(self.components().keys())

    def data(self, mmap_ok=True):
        """Primitive value as numpy array, Fortran dims reversed to C order."""
        if self.is_struct:
            raise TypeError("structure")
        off, n = self.f.dyn_offset(self.rid)
        nel = int(np.prod(self.shape)) if self.shape else 1
        bo = "<" if self._order == 1 else ">"
        if self._dtype == 1:
            dt = np.dtype(f"S{self._len}")
        else:
            dt = np.dtype(bo + _DT[self._dtype])
        a = np.frombuffer(self.f.buf, dtype=dt, count=nel, offset=off)
        if not mmap_ok:
            a = a.copy()
        if self._dtype == 4:
            a = (a & 1).astype(bool)
        return a.reshape(self.shape[::-1]) if self.shape else a[0]

    def tree(self, indent=0, maxdepth=6, out=None):
        out = [] if out is None else out
        pad = "  " * indent
        nm = self.name or "<top>"
        out.append(f"{pad}{nm} <{self.type}> {list(self.shape)}")
        if self.is_struct and indent < maxdepth:
            ncell = int(np.prod(self.shape or (1,)))
            for c in range(min(ncell, 1)):
                for ch in self.components(c).values():
                    ch.tree(indent + 1, maxdepth, out)
            if ncell > 1:
                out.append(f"{pad}  ... ({ncell} cells, showing cell 1)")
        return out
