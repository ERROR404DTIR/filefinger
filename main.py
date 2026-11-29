#!/usr/bin/env python3
"""Identify common file formats from their signatures, not their names."""
import argparse, json, sys
from pathlib import Path

RULES=[
("PNG",b"\x89PNG\r\n\x1a\n",(".png",)),("JPEG",b"\xff\xd8\xff",(".jpg",".jpeg")),
("GIF",b"GIF87a",(".gif",)),("GIF",b"GIF89a",(".gif",)),("PDF",b"%PDF-",(".pdf",)),
("ELF",b"\x7fELF",(".elf","")),("SQLite",b"SQLite format 3\x00",(".sqlite",".db")),
("GZIP",b"\x1f\x8b",(".gz",)),("7-Zip",b"7z\xbc\xaf\x27\x1c",(".7z",)),
("RAR",b"Rar!\x1a\x07",(".rar",)),("WASM",b"\x00asm\x01\x00\x00\x00",(".wasm",)),
("MIDI",b"MThd",(".mid",".midi")),("Ogg",b"OggS",(".ogg",".opus")),
("ID3 audio",b"ID3",(".mp3",)),("RIFF",b"RIFF",(".wav",".webp",".avi")),
("ZIP",b"PK\x03\x04",(".zip",".jar",".docx",".xlsx",".pptx",".odt",".epub")),
("BMP",b"BM",(".bmp",)),("TIFF little-endian",b"II*\x00",(".tif",".tiff")),
("TIFF big-endian",b"MM\x00*",(".tif",".tiff")),("WOFF",b"wOFF",(".woff",)),
("WOFF2",b"wOF2",(".woff2",)),("OpenType",b"OTTO",(".otf",)),
("TrueType",b"\x00\x01\x00\x00",(".ttf",)),
]
def identify(path):
    data=Path(path).read_bytes()[:512]
    ext=Path(path).suffix.lower()
    kind="unknown"; expected=()
    for name,magic,extensions in RULES:
        if data.startswith(magic):
            kind=name; expected=extensions
            if name=="RIFF" and len(data)>=12:
                subtype=data[8:12]
                kind={"WAVE":"WAV audio","WEBP":"WebP image","AVI ":"AVI video"}.get(subtype.decode("ascii","ignore"),"RIFF container")
                expected={"WAV audio":(".wav",),"WebP image":(".webp",),"AVI video":(".avi",)}.get(kind,extensions)
            break
    if data[4:8]==b"ftyp":
        kind="ISO Base Media (MP4 family)"; expected=(".mp4",".m4v",".mov")
    if len(data)>=262 and data[257:262]==b"ustar":
        kind="TAR archive"; expected=(".tar",)
    if kind=="unknown" and len(data)>=2 and data[0]==0xFF and data[1]&0xE0==0xE0:
        kind="MPEG audio frame"; expected=(".mp3",)
    return {"file":str(path),"extension":ext or "(none)","detected":kind,
            "expected_extensions":list(expected),"mismatch":bool(expected and ext not in expected)}
def self_test():
    assert identify_bytes(b"\x89PNG\r\n\x1a\nrest",".png")["detected"]=="PNG"
    assert identify_bytes(b"%PDF-1.7",".txt")["mismatch"]
    assert identify_bytes(b"RIFFxxxxWAVEdata",".wav")["detected"]=="WAV audio"
    print("filefinger self-test: OK")
def identify_bytes(data,ext):
    kind="unknown"; expected=()
    for name,magic,extensions in RULES:
        if data.startswith(magic):
            kind=name; expected=extensions
            if name=="RIFF" and len(data)>=12:
                subtype=data[8:12]
                kind={"WAVE":"WAV audio","WEBP":"WebP image","AVI ":"AVI video"}.get(subtype.decode("ascii","ignore"),"RIFF container")
                expected={"WAV audio":(".wav",),"WebP image":(".webp",),"AVI video":(".avi",)}.get(kind,extensions)
            break
    if data[4:8]==b"ftyp": kind="ISO Base Media (MP4 family)"; expected=(".mp4",".m4v",".mov")
    if len(data)>=262 and data[257:262]==b"ustar": kind="TAR archive"; expected=(".tar",)
    if kind=="unknown" and len(data)>=2 and data[0]==0xFF and data[1]&0xE0==0xE0: kind="MPEG audio frame"; expected=(".mp3",)
    return {"extension":ext or "(none)","detected":kind,"expected_extensions":list(expected),"mismatch":bool(expected and ext not in expected)}
def main():
    p=argparse.ArgumentParser(description="Detect file formats from magic bytes; files are never executed.")
    p.add_argument("files",nargs="*"); p.add_argument("--json",action="store_true"); p.add_argument("--self-test",action="store_true")
    a=p.parse_args()
    if a.self_test: self_test(); return 0
    if not a.files: p.error("provide one or more files")
    results=[]
    for name in a.files:
        try:
            item=identify(name); results.append(item)
        except OSError as exc: results.append({"file":name,"error":str(exc)})
    if a.json: print(json.dumps(results,indent=2))
    else:
        for x in results: print(f'{x["file"]}: {x.get("detected","error")}  ext={x.get("extension","")}'+("  [MISMATCH]" if x.get("mismatch") else "")+ (f'  ({x["error"]})' if "error" in x else ""))
    return 1 if any(x.get("mismatch") for x in results) else 0
if __name__=="__main__": raise SystemExit(main())
