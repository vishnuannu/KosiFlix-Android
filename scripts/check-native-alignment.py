#!/usr/bin/env python3
"""Inspect native ELF shared libraries packaged in the generated mobile APK for 16 KiB PT_LOAD alignment."""
from __future__ import annotations
import struct, sys, zipfile
from pathlib import Path

PAGE = 16 * 1024
EXPECTED = {"arm64-v8a": (2, 183), "armeabi-v7a": (1, 40)}

def inspect(data: bytes, label: str) -> list[str]:
    errors=[]
    if len(data)<16 or data[:4]!=b"\x7fELF": return [f"{label}: not an ELF shared object"]
    cls, enc=data[4], data[5]
    if cls not in (1,2) or enc not in (1,2): return [f"{label}: unsupported ELF class/encoding"]
    e="<" if enc==1 else ">"
    fmt=e+("HHIIIIIHHHHHH" if cls==1 else "HHIQQQIHHHHHH")
    if len(data)<16+struct.calcsize(fmt): return [f"{label}: truncated ELF header"]
    h=struct.unpack_from(fmt,data,16)
    machine=h[1]
    abi=label.split("/")[1]
    expected=EXPECTED.get(abi)
    if expected and (cls,machine)!=expected:
        errors.append(f"{label}: wrong ELF ABI class={cls}, machine={machine}")
    phoff, entsize, count=h[4],h[8],h[9]
    pfmt=e+("IIIIIIII" if cls==1 else "IIQQQQQQ")
    need=struct.calcsize(pfmt)
    if entsize<need or phoff+entsize*count>len(data): return errors+[f"{label}: invalid program header table"]
    loads=[]
    for i in range(count):
        v=struct.unpack_from(pfmt,data,phoff+i*entsize)
        if cls==1:
            typ,off,vaddr,_,_,_,_,align=v
        else:
            typ,_,off,vaddr,_,_,_,align=v
        if typ==1: loads.append((off,vaddr,align))
    if not loads: errors.append(f"{label}: no PT_LOAD segments")
    for i,(off,addr,align) in enumerate(loads,1):
        if align<PAGE: errors.append(f"{label}: PT_LOAD #{i} p_align=0x{align:x}, needs >=0x{PAGE:x}")
        elif (off-addr)%align: errors.append(f"{label}: PT_LOAD #{i} offset/address alignment mismatch")
    return errors

def main():
    apk_dir=Path("app/build/outputs/apk/mobile/debug")
    apks=sorted(apk_dir.glob("*.apk"))
    if not apks:
        print(f"FAIL: no mobile debug APK found in {apk_dir}",file=sys.stderr); return 2
    errors=[]
    for apk in apks:
        with zipfile.ZipFile(apk) as z:
            libs=[n for n in z.namelist() if n.startswith("lib/") and n.endswith(".so")]
            for name in libs:
                parts=name.split("/")
                if len(parts)<3 or parts[1] not in EXPECTED:
                    errors.append(f"{apk.name}:{name}: unsupported/unexpected ABI path"); continue
                errors.extend(inspect(z.read(name),f"{apk.name}:{name}"))
        print(f"Inspected {apk}: packaged native libraries checked")
    if errors:
        print("FAIL: native 16 KiB alignment verification",file=sys.stderr)
        for e in errors: print(" - "+e,file=sys.stderr)
        return 1
    print("PASS: all native libraries packaged in mobile APK meet 16 KiB ELF alignment requirements")
    return 0

if __name__=="__main__": raise SystemExit(main())
