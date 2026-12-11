# Overpass Turbo queries (OpenStreetMap, ODbL)

Export each result as GeoJSON and pass it to `prep_osm.py` (the raw exports are not committed).

1. **Campania** (`--campania`), bbox 40.45,13.75,41.25,15.0: coastline, named rivers, `place=city|town`, `natural=volcano`, `admin_level=6`.
2. **Eifel overview** (`--eifel`), bbox 50.20,6.40,50.37,6.75: water, rivers, primary to tertiary roads, places, wood/forest.
3. **Auel Maar close-up** (`--auel`), bbox 50.276,6.585,50.288,6.605.
4. **West Eifel volcanoes and maars** (`--volcanoes`), bbox 50.00,6.30,50.45,7.25: `natural=volcano`, `volcano:type`, named water with Maar, Weiher or See, towns, named rivers. OSM tagging of volcanoes is patchy, so the figure says "as mapped in OpenStreetMap".

# Geology
`prep_geology.py` cuts the classes Pyroclastic and Effusive out of `guek250_petrography_classified.gpkg` (fionaschenk/petrography-classification, MIT) into `wevf_geology.json`.
Credit: GÜK250 © BGR, Hannover, 2026, modified (GeoNutzV). The GADM-derived Germany boundary of that repository is not used and not redistributed.
