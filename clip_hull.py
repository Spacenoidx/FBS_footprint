import geopandas as gpd

def clip_hull_to_land(hull_path, land_path, output_path):
    """
    Clips a convex hull GeoJSON to only include land areas based on a US states GeoJSON.

    Parameters:
    - hull_path: str, path to the convex hull GeoJSON file.
    - land_path: str, path to the US states or land boundary GeoJSON/Shapefile.
    - output_path: str, path to save the clipped land-only polygon GeoJSON.
    """
    # 1. Load your saved SEC convex hull GeoJSON
    hull = gpd.read_file(hull_path)

    # 2. Load a US states or land boundary GeoJSON/Shapefile (e.g., Census cb_2023_us_state_20m)
    us_land = gpd.read_file(land_path).to_crs(hull.crs)

    # 3. Dissolve all states into a single land polygon and clip the hull
    land_only_hull = gpd.clip(hull, us_land.dissolve())

    # 4. Export the clipped land-only polygon
    land_only_hull.to_file(output_path, driver="GeoJSON")

# Example usage:
# clip_hull_to_land("sec_hull.geojson", "us_states.geojson", "sec_hull_land_only.geojson")

# 3. Dissolve all states into a single land polygon and clip the hull
#land_only_hull = gpd.clip(hull, us_land.dissolve())

# 4. Export the clipped land-only polygon
#land_only_hull.to_file("sec_hull_land_only.geojson", driver="GeoJSON") 
###

clip_hull_to_land("sec_hull.geojson", "us_states.geojson", "sec_hull_land_only2.geojson")
