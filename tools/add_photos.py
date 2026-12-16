"""Fill Pressie Finder's PHOTOS map from an Awin product feed (CSV) and/or a folder of your own photos.

Usage:
  python3 add_photos.py index.html --feed awin_feed.csv      # licensed feed images, prices and affiliate deep links
  python3 add_photos.py index.html --photos photos/           # your own photos, named after the gift (e.g. "Liar's UNO card game.jpg")
Feed photos are licensed only to promote that shop, so each matched gift is switched to that shop's Awin link and price.
Prints what it matched; writes index.html in place (a .bak copy is kept).
"""
import csv, difflib, json, re, shutil, sys, argparse, os

def norm(s): return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("&", "and"))
def sim(a, b):  # share of the gift's words found in the feed name, blended with plain string likeness
    wa = [w for w in norm(a).split() if len(w) > 2]; wb = set(norm(b).split())
    words = sum(w in wb for w in wa) / max(len(wa), 1)
    return max(words, difflib.SequenceMatcher(None, norm(a), norm(b)).ratio())

ap = argparse.ArgumentParser(); ap.add_argument("page"); ap.add_argument("--feed"); ap.add_argument("--photos"); ap.add_argument("--min", type=float, default=0.72); ap.add_argument("--shop", help="shop name to show on the card, e.g. \"The Entertainer\" (default: the feed's merchant_name)")
a = ap.parse_args()
html = open(a.page, encoding="utf-8").read()
names = re.findall(r'^\["(.+?)",[\d.]+,"[^"]+","https', html, re.M)
photos = json.loads(re.search(r"const PHOTOS = (\{.*?\});", html, re.S).group(1))
links = {}
if a.feed:
    rows = list(csv.DictReader(open(a.feed, encoding="utf-8-sig")))
    pick = lambda r, *ks: next((r[k] for k in ks if r.get(k)), "")
    feed = [(norm(pick(r, "product_name")), r) for r in rows]
    for n in names:
        best = max(feed, key=lambda f: sim(n, f[0]), default=None)
        if not best: break
        score = sim(n, best[0])
        r = best[1]; img = pick(r, "large_image", "merchant_image_url", "aw_image_url")
        if score >= a.min and img:
            photos[n] = img; links[n] = (pick(r, "aw_deep_link"), pick(r, "search_price", "store_price"), a.shop or pick(r, "merchant_name"))
            print(f"FEED  {score:.2f}  {n}  <-  {pick(r,'product_name')} ({pick(r,'merchant_name')}) £{links[n][1]}")
if a.photos:
    for f in sorted(os.listdir(a.photos)):
        stem, ext = os.path.splitext(f)
        if ext.lower() not in (".jpg", ".jpeg", ".png", ".webp"): continue
        m = difflib.get_close_matches(norm(stem), [norm(n) for n in names], 1, 0.6)
        if m:
            n = next(x for x in names if norm(x) == m[0]); photos[n] = os.path.join(os.path.basename(os.path.normpath(a.photos)), f); print(f"OWN   {n}  <-  {f}")
        else: print(f"SKIP  {f} (no gift with a similar name)")
shutil.copy(a.page, a.page + ".bak")
html = re.sub(r"const PHOTOS = \{.*?\};", "const PHOTOS = " + json.dumps(photos, ensure_ascii=False, indent=0).replace("\n", "") + ";", html, flags=re.S)
for n, (link, price, shop) in links.items():  # the photo comes from this shop's feed, so the gift must link to (and be labelled as) this shop
    m = re.search(r'^\["' + re.escape(n) + r'",([\d.]+),"([^"]+)","([^"]+)"', html, re.M)
    if m and link:
        p = price if re.fullmatch(r"[\d.]+", price or "") else m.group(1)
        html = html[:m.start()] + f'["{n}",{float(p):g},"{shop or m.group(2)}","{link}"' + html[m.end():]
open(a.page, "w", encoding="utf-8").write(html)
print(f"{len(photos)} of {len(names)} gifts now have a real photo.")
