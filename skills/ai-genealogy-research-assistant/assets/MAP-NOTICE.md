# Offline map

The bundled land.path is derived from [Natural Earth land at 1:110m](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/), using the [land polygon dataset](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson). Natural Earth data are [public domain](https://www.naturalearthdata.com/about/terms-of-use/).

The path uses a simple equirectangular projection with coordinates rounded to one hundredth of a degree. The map is for geographic context, without street-level detail on the base layer. No map service receives family information.

## Interactive map

The offline map uses [Natural Earth vector data](https://github.com/nvkelso/natural-earth-vector/tree/master/geojson). The simplified equirectangular display is intended for regional orientation. Coastlines and boundaries are generalized and may not align exactly at high zoom. They reflect modern geography and do not settle jurisdictional or historical boundary questions.

The regional layer includes Australia, Brazil, Canada, China, India, Indonesia, Russia, South Africa and the United States. It is omitted at world scale to keep the map legible. Country, regional, water and reference city names are selectively displayed at different scales. Only numbered pins represent project records. Some labels or pins are suppressed in dense areas. Use the index to select them.

For maintainers, place these public-domain GeoJSON files in a local folder and run `python3 tools/map_layers.py DIRECTORY` from the repository root. The script simplifies geometry and regenerates the data inside the HTML template. Rebuild the kit and demo afterward.

- ne_50m_land.geojson
- ne_50m_admin_0_boundary_lines_land.geojson
- ne_50m_admin_1_states_provinces_lines.geojson
- ne_50m_admin_1_states_provinces.geojson
- ne_110m_admin_0_countries.geojson
- ne_110m_populated_places_simple.geojson
- ne_50m_lakes.geojson

## U.S. jurisdiction overlays

[Newberry Library, Atlas of Historical County Boundaries](https://publications.newberry.org/ahcb/downloads/united_states.html), generalized 0.01 degree compilations. [Reuse terms](https://publications.newberry.org/ahcb/downloads/states.html). The county layer contains 17,727 configurations and the state and territory layer 220. Start and end dates are inclusive. The [U.S. Census Bureau 2024 county file](https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_5m.zip) adds 3,235 modern county and equivalent shapes. Modern coastlines, islands and historic shorelines may differ. Blank areas can indicate missing coverage. County shapes are included within roughly four degrees of recorded coordinates. Historical outlines replace modern political lines. Use Modern for international reference.

To rebuild from the [county ZIP](https://publications.newberry.org/ahcb/downloads/gis/US_AtlasHCB_Counties_Gen01.zip), extract the county shapefile and its sidecars. Download the [state ZIP](https://publications.newberry.org/ahcb/downloads/gis/US_AtlasHCB_StateTerr_Gen01.zip) and Census file above. With pyshp 3.2 and Shapely 2.2, run `python3 tools/pack_boundaries.py county.shp states.zip census.zip` using the actual paths. The packer rounds coordinates to 0.001 degrees for storage, encodes relative SVG segments and stores compressed text chunks. Rebuild the demo and distribution and run the tests. No GIS package or network access is required during research.
