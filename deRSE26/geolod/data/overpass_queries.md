# Overpass Turbo queries (OpenStreetMap, ODbL)

Export each result as GeoJSON and pass it to `prep_osm.py` (the raw exports are not committed).

1. **Campania** (`--campania`), bbox 40.15,13.55,41.30,15.55: coastline, named rivers, `place=city|town`, `natural=volcano`.
2. **Eifel overview** (`--eifel`), bbox 50.20,6.40,50.37,6.75: water, rivers, primary to tertiary roads, places, wood/forest.
3. **Auel Maar wider** (`--auel`), bbox 50.262,6.565,50.302,6.635: highway, landuse, natural water/wood/scrub, `place`, named volcano/peak.
5. **Dry maars** (`--dry`), bbox 50.00,6.30,50.45,7.25: `volcano:type~maar`, `name~Maar`, `geological=volcanic_vent`.
4. **West Eifel volcanoes and maars** (`--volcanoes`), bbox 50.00,6.30,50.45,7.25: `natural=volcano`, `volcano:type`, named water with Maar, Weiher or See, towns, named rivers. OSM tagging of volcanoes is patchy, so the figure says "as mapped in OpenStreetMap".
6. **Close-up of both maars in one go** (`--auel`, replaces 3 and the Dehner export), bbox 50.262,6.455,50.325,6.645: landuse, natural, highway, waterway, place.

```
[out:json][timeout:180][bbox:50.262,6.455,50.325,6.645];
(
  nwr["landuse"];
  nwr["natural"];
  way["highway"];
  way["waterway"];
  nwr["place"];
);
out geom;
```

# Elevation (optional, for contour lines and hillshade in panel C)
Copernicus GLO-30 (30 m), tile N50 E006 (covers 6-7 degrees E, 50-51 degrees N): `https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N50_00_E006_00_DEM/Copernicus_DSM_COG_10_N50_00_E006_00_DEM.tif`. Alternative: OpenTopography portal, dataset Copernicus GLO-30, bounding box 6.40,50.20,6.70,50.35, output GeoTIFF.

Run (Windows cmd, one line): `cd /d C:\git\figures-tmp-help\deRSE26\geolod && pip install shapely rasterio scikit-image pillow && python prep_closeup.py --osm closeup.geojson && python prep_dem.py --tif cop_N50E006.tif`. The raw export and the tile are not committed; `data/osm_closeup.json` and `data/dem_c.json` are the derived files.
Credit for the DEM: Contains modified Copernicus DEM GLO-30 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA.

# Geology
`prep_geology.py` cuts the classes Pyroclastic and Effusive out of `guek250_petrography_classified.gpkg` (fionaschenk/petrography-classification, MIT) into `wevf_geology.json`.
Credit: GÜK250 © BGR, Hannover, 2026, modified (GeoNutzV). The GADM-derived Germany boundary of that repository is not used and not redistributed.

# Relief under the overview maps (panel A of ci_campania and ci_eifel)
Copernicus GLO-90 (90 m), 1-degree tiles `Copernicus_DSM_COG_30_<N..>_00_<E...>_00_DEM.tif` (same bucket scheme, `copernicus-dem-90m`). Campania: N40 and N41 x E013, E014, E015 (6 tiles); West Eifel: N50 x E006, E007 (2 tiles). The raw tiles are not committed.

Run (Windows cmd, one line): `cd /d C:\git\figures-tmp-help\deRSE26\geolod && pip install rasterio scipy pillow && python prep_dem_campania.py --tif <6 tiles> && python prep_dem_eifel.py --tif N50E006.tif N50E007.tif`. Derived files: `data/dem_campania.json`, `data/dem_eifel.json` (shaded-relief PNG, azimuth 315, altitude 40).
Credit: Contains modified Copernicus DEM GLO-90 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA.
