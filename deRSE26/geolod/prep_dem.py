"""Contours (10 m) and a soft hillshade for panel C of ci_eifel from the Copernicus GLO-30 tile N50 E006 (not committed) -> data/dem_c.json.
Contains modified Copernicus DEM GLO-30 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA.
  cd /d C:\\git\\figures-tmp-help\\deRSE26\\geolod && pip install rasterio scikit-image pillow && python prep_dem.py --tif cop_N50E006.tif"""
import argparse, base64, io, json, math, os
import numpy as np, rasterio
from rasterio.windows import from_bounds
from scipy.ndimage import gaussian_filter, zoom
from skimage.measure import find_contours
from PIL import Image
from shapely.geometry import LineString
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--tif', required=True); a = ap.parse_args()
B = (6.455, 50.258, 6.645, 50.330)
r = rasterio.open(a.tif); w = from_bounds(*B, r.transform).round_offsets().round_lengths()
z = r.read(1, window=w).astype('float64'); t = r.window_transform(w)
Z = 4; zs = zoom(gaussian_filter(z, 1.0), Z, order=3); ny, nx = zs.shape
lon = lambda c: t.c + (c + 0.5) / Z * t.a; lat = lambda rr: t.f + (rr + 0.5) / Z * t.e
b = [round(lon(0), 5), round(lat(ny - 1), 5), round(lon(nx - 1), 5), round(lat(0), 5)]
cont = {}
for lev in range(int(math.ceil(zs.min() / 10) * 10), int(zs.max()) + 1, 10):
    ls = [[[round(x, 5), round(y, 5)] for x, y in LineString([(lon(c), lat(rr)) for rr, c in l[::2]]).simplify(0.00004).coords] for l in find_contours(zs, lev) if len(l) > 16]
    if ls: cont[lev] = ls
dy = 30.7 / Z; dx = 29.6 / Z
gy, gx = np.gradient(zs, dy, dx); slope = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
az, alt = math.radians(315), math.radians(40)
ill = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - asp)
flat = math.sin(alt); sh = np.clip((flat - ill) * 1.8, 0, 0.42); hi = np.clip((ill - flat) * 1.4, 0, 0.30)
rgba = np.zeros((ny, nx, 4), 'uint8'); rgba[..., :3] = np.where((sh > 0)[..., None], 0, 255); rgba[..., 3] = (np.maximum(sh, hi) * 255).astype('uint8')
buf = io.BytesIO(); Image.fromarray(rgba, 'RGBA').resize((nx // 4, ny // 4), Image.LANCZOS).save(buf, 'PNG')
json.dump(dict(b=b, contours={str(k): v for k, v in cont.items()}, png=base64.b64encode(buf.getvalue()).decode(), zmin=float(z.min()), zmax=float(z.max())), open(os.path.join(HERE, 'data', 'dem_c.json'), 'w'), separators=(',', ':'))
print('bounds', b, 'levels', len(cont), 'elev', z.min(), z.max(), 'png KB', len(buf.getvalue()) // 1024)
