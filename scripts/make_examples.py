"""Generate synthetic, fictional example images (no real personal data)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "examples"; OUT.mkdir(exist_ok=True)

def font(size, bold=False):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]:
        try: return ImageFont.truetype(p, size)
        except Exception: pass
    return ImageFont.load_default()

def receipt(path, lines, title="KOPI SENJA"):
    W, H = 720, 110 + 44 * len(lines)
    img = Image.new("RGB", (W, H), (252, 250, 244)); d = ImageDraw.Draw(img)
    d.text((W//2, 46), title, font=font(34, True), fill=(30, 30, 30), anchor="mm")
    d.text((W//2, 86), "Jl. Merdeka No. 8, Bandung", font=font(20), fill=(90, 90, 90), anchor="mm")
    y = 130
    for left, right in lines:
        if left == "-":
            d.line([(40, y+10), (W-40, y+10)], fill=(160, 160, 160), width=2)
        else:
            bold = left.startswith("*"); left = left.lstrip("*")
            d.text((44, y), left, font=font(23, bold), fill=(25, 25, 25))
            if right: d.text((W-44, y), right, font=font(23, bold), fill=(25, 25, 25), anchor="ra")
        y += 44
    img.save(path); return img

# 1) clear receipt — arithmetic consistent: 38000+25000+12000=75000, +11% tax 8250 = 83250
receipt(OUT/"receipt-clear.png", [
    ("Tanggal: 2026-12-20", ""), ("-", ""),
    ("2 x Kopi Susu 19000", "38000"),
    ("1 x Roti Bakar 25000", "25000"),
    ("1 x Air Mineral 12000", "12000"),
    ("-", ""), ("Subtotal", "75000"), ("Pajak 11%", "8250"),
    ("*TOTAL (IDR)", "*83250"), ("Bayar: QRIS", ""),
])

# 2) tricky receipt — faded, rotated, and the PRINTED total is wrong on purpose:
#    items 45000+30000=75000, tax 7500 => 82500, but paper says 85200.
#    A good agent must flag it, not book it.
img = receipt(OUT/"receipt-tricky.png", [
    ("Tanggal: 2026-12-21", ""), ("-", ""),
    ("1 x Nasi Ayam 45000", "45000"),
    ("1 x Es Teh Manis 30000", "30000"),
    ("-", ""), ("Subtotal", "75000"), ("Pajak 10%", "7500"),
    ("*TOTAL (IDR)", "*85200"), ("Bayar: Tunai", ""),
], title="WARUNG BU TINI")
img = img.rotate(4, expand=True, fillcolor=(235, 232, 225))
img = img.filter(ImageFilter.GaussianBlur(1.6))
# fade: blend toward paper colour
img = Image.blend(img, Image.new("RGB", img.size, (245, 242, 235)), 0.35)
img.save(OUT/"receipt-tricky.png")

# 3) chart — monthly cups sold
W, H = 900, 620
img = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(img)
d.text((W//2, 44), "Cups Sold per Month — Kopi Senja 2026", font=font(28, True), fill=(25,25,25), anchor="mm")
data = [("Jan", 320), ("Feb", 410), ("Mar", 385), ("Apr", 520), ("May", 610), ("Jun", 575)]
base, top, left = 520, 120, 110; bw = 92; gap = 28; vmax = 700
d.line([(left, base), (W-50, base)], fill=(60,60,60), width=3)
d.line([(left, top), (left, base)], fill=(60,60,60), width=3)
for i, (lab, v) in enumerate(data):
    x = left + 30 + i*(bw+gap); h = (base-top) * v / vmax
    d.rectangle([x, base-h, x+bw, base], fill=(14, 116, 110))
    d.text((x+bw//2, base-h-24), str(v), font=font(23, True), fill=(25,25,25), anchor="mm")
    d.text((x+bw//2, base+26), lab, font=font(23), fill=(25,25,25), anchor="mm")
d.text((36, H//2), "cups", font=font(22), fill=(90,90,90), anchor="mm")
img.save(OUT/"chart-cups.png")

# 4) product label with expiry
W, H = 760, 520
img = Image.new("RGB", (W, H), (250, 247, 238)); d = ImageDraw.Draw(img)
d.rectangle([24, 24, W-24, H-24], outline=(14, 116, 110), width=5)
d.text((W//2, 92), "SUSU SEGAR SENJA", font=font(38, True), fill=(20,60,58), anchor="mm")
d.text((W//2, 146), "Fresh Milk 1 Litre", font=font(26), fill=(70,70,70), anchor="mm")
for i, line in enumerate(["Net weight: 1000 ml", "Best before: 2027-01-05",
                          "Keep refrigerated at 4°C", "Warning: contains lactose"]):
    d.text((70, 220 + i*62), line, font=font(27), fill=(30,30,30))
img.save(OUT/"label-milk.png")
print("wrote", sorted(p.name for p in OUT.glob("*.png")))
