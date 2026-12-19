"""Relief (hillshade plus a faint elevation tint, same recipe as prep_dem_campania.py) for the whole CI region -> data/dem_region.json.
Source: Terrain Tiles on AWS Open Data (Terrarium PNG tiles; SRTM, GMTED2010, ETOPO1 and others), downloaded by this script and cached in data/dem_cache/.
At 1.7 km per pixel (zoom 6) relief is much gentler than at the 90 m of the Campania map, hence the larger vertical exaggeration (--exag).
  cd /d C:\\git\\figures-tmp-help\\deRSE26\\geolod && pip install numpy scipy pillow && python prep_dem_region.py && python figs.py ci_region
Tune the look without downloading again: python prep_dem_region.py --exag 7 --zmax 2200     (tiles come from data/dem_cache/)"""
import argparse, base64, io, json, math, os, time, urllib.request
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
B = (3.0, 30.5, 48.0, 56.5)                                            # lon0, lat0, lon1, lat1: the same frame as ci_region() in figs.py
URL = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'

def tile_xy(lon, lat, z):
    n = 2 ** z; return (lon + 180) / 360 * n, (0.5 - math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / (2 * math.pi)) * n

def fetch_tile(z, x, y, cache):
    p = os.path.join(cache, f'{z}_{x}_{y}.png')
    if not os.path.exists(p):
        for k in range(4):
            try:
                req = urllib.request.Request(URL.format(z=z, x=x, y=y), headers={'User-Agent': 'figures-tmp-help/ci_region'})
                data = urllib.request.urlopen(req, timeout=60).read(); open(p, 'wb').write(data); break
            except Exception as e:
                if k == 3: raise SystemExit(f'tile {z}/{x}/{y} failed: {e}')
                time.sleep(2 * (k + 1))
    a = np.asarray(Image.open(p).convert('RGB'), dtype='float64')
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768            # Terrarium: metres

def build(a, fetch=fetch_tile):
    cache = os.path.join(HERE, 'data', 'dem_cache'); os.makedirs(cache, exist_ok=True)
    pad = 0.5; lon0, lat0, lon1, lat1 = B[0] - pad, B[1] - pad, B[2] + pad, B[3] + pad
    xa, ya = tile_xy(lon0, lat1, a.zoom); xb, yb = tile_xy(lon1, lat0, a.zoom)
    x0, x1, y0, y1 = int(xa), int(xb), int(ya), int(yb)
    print(f'zoom {a.zoom}: {(x1 - x0 + 1) * (y1 - y0 + 1)} tiles')
    mos = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256))
    for ty in range(y0, y1 + 1):
        for tx in range(x0, x1 + 1): mos[(ty - y0) * 256:(ty - y0 + 1) * 256, (tx - x0) * 256:(tx - x0 + 1) * 256] = fetch(a.zoom, tx, ty, cache)
    nx = a.width; ny = round(nx * (B[3] - B[1]) / (B[2] - B[0]))
    lons = B[0] + (np.arange(nx) + 0.5) / nx * (B[2] - B[0]); lats = B[3] - (np.arange(ny) + 0.5) / ny * (B[3] - B[1])      # row 0 = north
    px = np.array([tile_xy(lo, 40, a.zoom)[0] for lo in lons]); py = np.array([tile_xy(10, la, a.zoom)[1] for la in lats])
    gx_, gy_ = np.meshgrid((px - x0) * 256 - 0.5, (py - y0) * 256 - 0.5)
    z = map_coordinates(mos, [gy_, gx_], order=1, mode='nearest')
    dx = ((B[2] - B[0]) / nx * 111320 * np.cos(np.radians(lats)))[:, None]; dy = (B[3] - B[1]) / ny * 110574
    zs = gaussian_filter(z, a.sigma) * a.exag
    gy = np.gradient(zs, axis=0) / dy; gx = np.gradient(zs, axis=1) / dx
    slope = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
    az, alt = math.radians(315), math.radians(40)
    ill = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - asp)
    flat = math.sin(alt); sh = np.clip((flat - ill) * 1.1, 0, 0.30); hi = np.clip((ill - flat) * 0.9, 0, 0.22)
    land = np.array([0xf3, 0xf0, 0xe7], float); tint = np.array([0x9c, 0x8a, 0x5f], float)
    tt = (np.clip(z, 0, a.zmax) / a.zmax) ** 0.8 * 0.30
    rgb = land[None, None, :] * (1 - tt[..., None]) + tint[None, None, :] * tt[..., None]
    rgb = rgb * (1 - sh[..., None]) + 255 * hi[..., None]
    alpha = (gaussian_filter((z > 1.5).astype(float), 0.7) * 255).astype('uint8')
    img = Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype('uint8'), alpha]), 'RGBA')
    buf = io.BytesIO(); img.save(buf, 'PNG', optimize=False)
    out = os.path.join(HERE, 'data', 'dem_region.json')
    json.dump(dict(b=list(B), png=base64.b64encode(buf.getvalue()).decode(), zmax=float(z.max())), open(out, 'w'), separators=(',', ':'))
    print('grid', nx, 'x', ny, 'zmax', round(float(z.max())), 'm; shade max', round(float(sh.max()), 2), 'png KB', len(buf.getvalue()) // 1024, '->', out)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--zoom', type=int, default=6, help='tile zoom: 6 = 1.7 km/px at 43 N (about 70 tiles), 7 = 0.9 km/px (about 350 tiles)')
    ap.add_argument('--width', type=int, default=2200, help='pixel width of the relief image')
    ap.add_argument('--exag', type=float, default=5.0, help='vertical exaggeration of the hillshade (more = stronger shadows)')
    ap.add_argument('--zmax', type=float, default=2500.0, help='elevation (m) at which the beige tint is strongest')
    ap.add_argument('--sigma', type=float, default=0.8, help='smoothing before shading (pixels)')
    build(ap.parse_args())
