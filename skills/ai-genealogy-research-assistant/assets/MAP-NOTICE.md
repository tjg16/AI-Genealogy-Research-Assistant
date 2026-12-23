# Offline map

The bundled land.path is derived from [Natural Earth land at 1:110m](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/), using the [land polygon dataset](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson). Natural Earth data are [public domain](https://www.naturalearthdata.com/about/terms-of-use/).

The path uses a simple equirectangular projection with coordinates rounded to one hundredth of a degree. The map is for geographic context, without street-level detail or historical jurisdiction boundaries. No map service receives family information.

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
