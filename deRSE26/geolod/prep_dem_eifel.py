"""Relief shading overlay for the West Eifel map (panel A of ci_eifel) from Copernicus GLO-90 tiles -> data/dem_eifel.json.
Contains modified Copernicus DEM GLO-90 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA.
  cd /d C:\\git\\figures-tmp-help\\deRSE26\\geolod && pip install rasterio pillow scipy && python prep_dem_eifel.py --tif N50E006.tif N50E007.tif"""
import argparse, base64, io, json, math, os
import numpy as np, rasterio
from rasterio.merge import merge
from scipy.ndimage import gaussian_filter
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--tif', nargs='+', required=True); ap.add_argument('--width', type=int, default=1100); a = ap.parse_args()
B = (6.19, 49.99, 7.36, 50.51)
z, t = merge([rasterio.open(p) for p in a.tif], bounds=B)
z = z[0].astype('float64'); ny, nx = z.shape
dx = 0.0008333 * 111320 * math.cos(math.radians(50.25)); dy = 0.0008333 * 110574
zs = gaussian_filter(z, 0.8) * 2.0
gy, gx = np.gradient(zs, dy, dx); slope = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
az, alt = math.radians(315), math.radians(40)
ill = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - asp)
flat = math.sin(alt); sh = np.clip((flat - ill) * 1.5, 0, 0.40); hi = np.clip((ill - flat) * 1.2, 0, 0.28)
val = np.where(sh > 0, 0, 255).astype('uint8'); al = (np.maximum(sh, hi) * 255).astype('uint8')
img = Image.fromarray(np.dstack([val, al]), 'LA').resize((a.width, round(a.width * ny / nx)), Image.LANCZOS)
buf = io.BytesIO(); img.save(buf, 'PNG')
json.dump(dict(b=list(B), png=base64.b64encode(buf.getvalue()).decode()), open(os.path.join(HERE, 'data', 'dem_eifel.json'), 'w'), separators=(',', ':'))
print('shape', z.shape, 'png KB', len(buf.getvalue()) // 1024, 'zmax', z.max())
