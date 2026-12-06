"""Tambahkan kamera sekitar UNMUL (Gunung Kelua) ke data/cameras.json
sebagai grup 'Area UNMUL'. Jalankan sekali:  python scripts/add_unmul.py
"""
import re
import json
import time
import os
import requests

BASE = "https://atcsindonesia.com"
LIST_URL = f"{BASE}/cctv/samarinda"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) FloodMonitor/1.0"}

UNMUL_KW = [
    "Unmul", "M. Yamin", "M Yamin", "Muara Pahu", "Kelua", "Mugirejo",
    "Pramuka", "Sempaja", "Bung Tomo", "PM Noor", "Wahid Hasyim",
    "Air Putih", "Lembuswana", "Bantuas", "Perjuangan", "Griya Mukti",
    "Korpri", "Sindang Sari", "Tanah Merah", "Rawa Makmur", "Adi Sucipto",
    "Kebun Agung", "Gunung Lingai", "Anggur", "M. Said", "M Said",
    "Makaham", "Bengkuring", "Jelawat",
]
EXCLUDE = ["TPS"]

DATA = os.path.join("data", "cameras.json")


def is_unmul(name: str) -> bool:
    if any(x.lower() in name.lower() for x in EXCLUDE):
        return False
    return any(k.lower() in name.lower() for k in UNMUL_KW)


def extract_m3u8(html: str):
    m = re.search(r"https?://[^\s\"'<>\\]+\.m3u8[^\s\"'<>\\]*", html)
    return m.group(0) if m else None


def main():
    s = requests.Session()
    s.headers.update(HEADERS)
    print("Ambil daftar kamera...")
    html = s.get(LIST_URL, timeout=40).text
    anchors = re.findall(
        r'<a[^>]+href="(/cctv/samarinda/[^"]+)"[^>]*aria-label="([^"]+)"', html, re.S)

    matches = []
    seen = set()
    for href, label in anchors:
        slug = href.rstrip("/").split("/")[-1]
        name = re.sub(r"\s*-\s*Samarinda$", "", label).strip()
        name = re.sub(r"^CCTV\s+", "", name).strip()
        if slug in seen:
            continue
        seen.add(slug)
        if is_unmul(name):
            matches.append((slug, name))

    print(f"Kamera area UNMUL: {len(matches)}")

    existing = []
    if os.path.exists(DATA):
        with open(DATA, encoding="utf-8") as f:
            existing = json.load(f)
    by_id = {c["id"]: c for c in existing}

    unmul_entries = []
    for slug, name in matches:
        if slug in by_id:
            c = dict(by_id[slug])
            c["category"] = "Area UNMUL"
            unmul_entries.append(c)
        else:
            try:
                page = s.get(f"{BASE}/cctv/samarinda/{slug}", timeout=40).text
                m3u8 = extract_m3u8(page)
                if m3u8:
                    unmul_entries.append({
                        "id": slug, "name": name,
                        "category": "Area UNMUL", "stream_url": m3u8,
                    })
                    print(f"  + {name}")
                else:
                    print(f"  - {name} (tanpa stream)")
            except Exception as e:
                print(f"  ! {name}: {e}")
            time.sleep(0.3)

    unmul_ids = {c["id"] for c in unmul_entries}
    others = [c for c in existing if c["id"] not in unmul_ids]
    final = unmul_entries + others

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(final, f, ensure_ascii=False, indent=2)
    print(f"\nTotal kamera: {len(final)} (Area UNMUL: {len(unmul_entries)})")


if __name__ == "__main__":
    main()
