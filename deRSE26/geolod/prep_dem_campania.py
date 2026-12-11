"""Relief (hillshade plus a faint elevation tint) for the Campania map from Copernicus GLO-90 tiles -> data/dem_campania.json.
Contains modified Copernicus DEM GLO-90 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA.
  cd /d C:\\git\\figures-tmp-help\\deRSE26\\geolod && pip install rasterio pillow scipy && python prep_dem_campania.py --tif N40E013.tif N40E014.tif N40E015.tif N41E013.tif N41E014.tif N41E015.tif"""
import argparse, base64, io, json, math, os
import numpy as np, rasterio
from rasterio.merge import merge
from scipy.ndimage import gaussian_filter
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--tif', nargs='+', required=True); ap.add_argument('--width', type=int, default=1400); a = ap.parse_args()
B = (13.58, 40.30, 15.42, 41.17)
z, t = merge([rasterio.open(p) for p in a.tif], bounds=B)
z = z[0].astype('float64'); ny, nx = z.shape
dx = 0.0008333 * 111320 * math.cos(math.radians(40.7)); dy = 0.0008333 * 110574
zs = gaussian_filter(z, 0.8) * 2.5                                    # vertical exaggeration: the relief is subtle at 150 km
gy, gx = np.gradient(zs, dy, dx); slope = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
az, alt = math.radians(315), math.radians(40)
ill = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - asp)
flat = math.sin(alt); sh = np.clip((flat - ill) * 1.6, 0, 0.55); hi = np.clip((ill - flat) * 1.2, 0, 0.35)
land = np.array([0xf3, 0xf0, 0xe7], float); tint = np.array([0x9c, 0x8a, 0x5f], float)
tt = (np.clip(z, 0, 1500) / 1500) ** 0.8 * 0.45
rgb = land[None, None, :] * (1 - tt[..., None]) + tint[None, None, :] * tt[..., None]
rgb = rgb * (1 - sh[..., None]) + 255 * hi[..., None]
alpha = (gaussian_filter((z > 1.5).astype(float), 0.7) * 255).astype('uint8')
img = Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype('uint8'), alpha]), 'RGBA')
img = img.resize((a.width, round(a.width * ny / nx)), Image.LANCZOS)
buf = io.BytesIO(); img.save(buf, 'PNG', optimize=False)
json.dump(dict(b=list(B), png=base64.b64encode(buf.getvalue()).decode(), zmax=float(z.max())), open(os.path.join(HERE, 'data', 'dem_campania.json'), 'w'), separators=(',', ':'))
print('shape', z.shape, 'zmax', z.max(), 'png KB', len(buf.getvalue()) // 1024)
