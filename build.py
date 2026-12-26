import json
import os
import re
import urllib.request
from pathlib import Path

OUTPUT_NAME = "MEHMET ÖZTÜRK 5"
OUTPUT_ID = "mehmet_ozturk_5"
REPO_SLUG = os.environ.get("GITHUB_REPOSITORY", "Mehmetozturkedb/MEHMET-ZT-RK-5")
REPO_OWNER = REPO_SLUG.split("/", 1)[0]

SOURCE_MANIFESTS = [
    "https://falsisdev.github.io/anthology/manifest.json",
    "https://raw.githubusercontent.com/falsisdev/anthology/main/manifest.json",
    "https://raw.githubusercontent.com/manitux-app/nuvio-plugins/refs/heads/main/manifest.json",
    "https://repo.bigbullapp.com/nuvio/manifest.json",
    "https://raw.githubusercontent.com/onrcvndev/nuvio-plugin-tr/main/manifest.json",
    "https://raw.githubusercontent.com/justemir84/nuvio-dexter-plugin/main/manifest.json",
    "https://raw.githubusercontent.com/mooncrown04/nuviotr/refs/heads/main/manifest.json",
    "https://burhanb3.github.io/nuvio-tr-hd/manifest.json",
    "https://raw.githubusercontent.com/Wekmed/nuvio/refs/heads/main/manifest.json",
    "https://raw.githubusercontent.com/fmustafayaman/turkish-nuvio/main/manifest.json",
    "https://raw.githubusercontent.com/v1rtech/v1rtvbox/master/Nuvio/addons/manifest.json",
]

TURKISH_ALPHABET = "0123456789aAbBcCçCdDeEfFgGğGhHıIiİjJkKlLmMnNoOöÖpPrRsSşStTuUüÜvVyYzZ"
TURKISH_RANK = {ch: idx for idx, ch in enumerate(TURKISH_ALPHABET)}


def parse_version(version_val) -> tuple:
    if version_val is None:
        return (0,)
    parts = re.findall(r"\d+", str(version_val))
    return tuple(int(p) for p in parts) if parts else (0,)


def tr_sort_key(provider: dict):
    name = str(provider.get("name") or "").strip()
    ranks = [TURKISH_RANK.get(ch, len(TURKISH_ALPHABET) + ord(ch)) for ch in name]
    return (ranks, name)


def fetch_json(url: str):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json,text/plain,*/*"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def extract_providers(manifest_obj) -> list:
    if isinstance(manifest_obj, list):
        return [x for x in manifest_obj if isinstance(x, dict)]
    if isinstance(manifest_obj, dict):
        for key in ("scrapers", "providers", "addons", "plugins", "sources"):
            val = manifest_obj.get(key)
            if isinstance(val, list):
                return [x for x in val if isinstance(x, dict)]
    return []


def has_blocked_name(provider: dict) -> bool:
    name = str(provider.get("name") or "").strip().lower()
    return ("ani" in name) or ("anime" in name) or ("asya" in name)


def main():
    collected = []
    seen_urls = set()

    for url in SOURCE_MANIFESTS:
        if url in seen_urls:
            continue
        seen_urls.add(url)
        try:
            items = extract_providers(fetch_json(url))
            print(f"[OK] {url} -> {len(items)}")
            collected.extend(items)
        except Exception as exc:
            print(f"[WARN] {url} -> {exc}")

    # 2) Adında "ani", "anime" veya "asya" geçen sağlayıcıları ele
    filtered = [p for p in collected if not has_blocked_name(p)]

    # 1) Büyük/küçük harfe duyarlı aynı isimde tekilleştirme (en güncel sürüm)
    by_exact_name = {}
    for p in filtered:
        name = str(p.get("name") or "").strip()
        if not name:
            continue
        prev = by_exact_name.get(name)
        if prev is None or parse_version(p.get("version")) > parse_version(prev.get("version")):
            by_exact_name[name] = dict(p)

    # 3) Alfabetik sıralama
    scrapers = sorted(by_exact_name.values(), key=tr_sort_key)

    manifest = {
        "id": OUTPUT_ID,
        "name": OUTPUT_NAME,
        "version": "1.0.0",
        "author": REPO_OWNER,
        "scrapers": scrapers,
    }

    Path("manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[DONE] {len(scrapers)}")


if __name__ == "__main__":
    main()
