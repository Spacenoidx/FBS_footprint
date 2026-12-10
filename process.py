import geopandas as gpd

# 1. Load your saved SEC convex hull GeoJSON
hull = gpd.read_file("sec_hull.geojson")

# 2. Load a US states or land boundary GeoJSON/Shapefile (e.g., Census cb_2023_us_state_20m)
us_land = gpd.read_file("us_states.geojson").to_crs(hull.crs)

# 3. Dissolve all states into a single land polygon and clip the hull
land_only_hull = gpd.clip(hull, us_land.dissolve())

# 4. Export the clipped land-only polygon
land_only_hull.to_file("sec_hull_land_only.geojson", driver="GeoJSON")