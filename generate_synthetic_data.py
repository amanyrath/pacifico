#!/usr/bin/env python3
"""
Synthetic Data Generator for MVP+ Site Layouts

This script generates synthetic geospatial data for testing the MVP+ Site Layouts
tool, including property boundaries, topographic contours, exclusion zones, and
terrain metrics.

Usage:
    python generate_synthetic_data.py --output-dir ./synthetic_data --num-sites 5
"""

import argparse
import json
import os
import random
from pathlib import Path
from typing import List, Tuple, Dict
import xml.etree.ElementTree as ET
from xml.dom import minidom

import numpy as np
from shapely.geometry import Point, Polygon
from scipy.interpolate import griddata


class SyntheticDataGenerator:
    """Generates synthetic geospatial data for site layout testing."""

    def __init__(self, output_dir: str = "./synthetic_data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_property_boundary(
        self,
        center_lat: float,
        center_lon: float,
        size_acres: float,
        irregular: bool = True
    ) -> List[Tuple[float, float]]:
        """
        Generate a property boundary polygon.

        Args:
            center_lat: Latitude of property center
            center_lon: Longitude of property center
            size_acres: Size of property in acres
            irregular: Whether to create an irregular boundary

        Returns:
            List of (lon, lat) coordinate tuples
        """
        # Convert acres to approximate meters (1 acre ≈ 4047 m²)
        area_m2 = size_acres * 4047
        # Approximate radius for circular area
        radius_m = np.sqrt(area_m2 / np.pi)

        # Convert meters to approximate degrees (at mid-latitudes)
        # 1 degree latitude ≈ 111,000 meters
        # 1 degree longitude ≈ 111,000 * cos(latitude) meters
        radius_lat = radius_m / 111000
        radius_lon = radius_m / (111000 * np.cos(np.radians(center_lat)))

        # Generate polygon vertices
        if irregular:
            num_vertices = random.randint(8, 12)
        else:
            num_vertices = 4  # Rectangle

        angles = np.linspace(0, 2 * np.pi, num_vertices, endpoint=False)

        coords = []
        for angle in angles:
            # Add randomness to radius for irregular shapes
            if irregular:
                r_factor = random.uniform(0.7, 1.3)
            else:
                r_factor = 1.0

            lon = center_lon + radius_lon * r_factor * np.cos(angle)
            lat = center_lat + radius_lat * r_factor * np.sin(angle)
            coords.append((lon, lat))

        # Close the polygon
        coords.append(coords[0])

        return coords

    def generate_exclusion_zones(
        self,
        property_coords: List[Tuple[float, float]],
        num_zones: int = 3
    ) -> List[Dict]:
        """
        Generate exclusion zones within the property boundary.

        Args:
            property_coords: Property boundary coordinates
            num_zones: Number of exclusion zones to generate

        Returns:
            List of exclusion zone dictionaries with coords and type
        """
        property_poly = Polygon(property_coords)
        bounds = property_poly.bounds  # (minx, miny, maxx, maxy)

        exclusion_types = [
            "wetland",
            "protected_habitat",
            "archaeological_site",
            "flood_zone",
            "steep_slope"
        ]

        zones = []
        for i in range(num_zones):
            # Random point within property bounds
            while True:
                center_lon = random.uniform(bounds[0], bounds[2])
                center_lat = random.uniform(bounds[1], bounds[3])
                center = Point(center_lon, center_lat)

                if property_poly.contains(center):
                    break

            # Small circular exclusion zone
            radius_lon = (bounds[2] - bounds[0]) * random.uniform(0.05, 0.15)
            radius_lat = (bounds[3] - bounds[1]) * random.uniform(0.05, 0.15)

            angles = np.linspace(0, 2 * np.pi, 20, endpoint=True)
            zone_coords = [
                (center_lon + radius_lon * np.cos(a),
                 center_lat + radius_lat * np.sin(a))
                for a in angles
            ]

            zones.append({
                "type": random.choice(exclusion_types),
                "coordinates": zone_coords,
                "buffer_meters": random.randint(10, 50)
            })

        return zones

    def generate_terrain_elevation(
        self,
        property_coords: List[Tuple[float, float]],
        base_elevation: float = 100.0,
        terrain_type: str = "rolling"
    ) -> Dict:
        """
        Generate elevation data for the property.

        Args:
            property_coords: Property boundary coordinates
            base_elevation: Base elevation in meters
            terrain_type: Type of terrain (flat, rolling, hilly, mountainous)

        Returns:
            Dictionary with elevation grid data
        """
        property_poly = Polygon(property_coords)
        bounds = property_poly.bounds

        # Create grid
        grid_res = 50  # 50x50 grid
        lon_range = np.linspace(bounds[0], bounds[2], grid_res)
        lat_range = np.linspace(bounds[1], bounds[3], grid_res)
        lon_grid, lat_grid = np.meshgrid(lon_range, lat_range)

        # Generate elevation based on terrain type
        terrain_params = {
            "flat": {"variation": 5, "frequency": 1},
            "rolling": {"variation": 20, "frequency": 2},
            "hilly": {"variation": 50, "frequency": 3},
            "mountainous": {"variation": 100, "frequency": 4}
        }

        params = terrain_params.get(terrain_type, terrain_params["rolling"])

        # Create elevation using perlin-like noise simulation
        elevation = base_elevation + np.zeros_like(lon_grid)

        for freq in range(1, params["frequency"] + 1):
            amplitude = params["variation"] / freq
            elevation += amplitude * np.sin(freq * lon_grid * 100) * np.cos(freq * lat_grid * 100)
            elevation += amplitude * 0.5 * np.sin(freq * 1.7 * lon_grid * 100) * np.cos(freq * 1.3 * lat_grid * 100)

        # Add some random variation
        elevation += np.random.normal(0, params["variation"] * 0.1, elevation.shape)

        return {
            "lon_grid": lon_grid.tolist(),
            "lat_grid": lat_grid.tolist(),
            "elevation_grid": elevation.tolist(),
            "base_elevation": base_elevation,
            "terrain_type": terrain_type
        }

    def generate_contours(
        self,
        elevation_data: Dict,
        interval: float = 5.0
    ) -> List[Dict]:
        """
        Generate contour lines from elevation data.

        Args:
            elevation_data: Elevation grid data
            interval: Contour interval in meters

        Returns:
            List of contour line dictionaries
        """
        lon_grid = np.array(elevation_data["lon_grid"])
        lat_grid = np.array(elevation_data["lat_grid"])
        elevation_grid = np.array(elevation_data["elevation_grid"])

        min_elev = np.min(elevation_grid)
        max_elev = np.max(elevation_grid)

        contour_levels = np.arange(
            np.floor(min_elev / interval) * interval,
            np.ceil(max_elev / interval) * interval + interval,
            interval
        )

        contours = []
        for level in contour_levels:
            # Simple contour extraction (in production, use matplotlib.contour)
            # For synthetic data, we'll create simplified contours
            coords = []
            for i in range(0, elevation_grid.shape[0] - 1, 5):
                for j in range(0, elevation_grid.shape[1] - 1, 5):
                    if abs(elevation_grid[i, j] - level) < interval / 2:
                        coords.append((lon_grid[i, j], lat_grid[i, j]))

            if len(coords) > 2:
                contours.append({
                    "elevation": float(level),
                    "coordinates": coords
                })

        return contours

    def generate_property_entry(
        self,
        property_coords: List[Tuple[float, float]]
    ) -> Tuple[float, float]:
        """
        Generate a property entry point along the boundary.

        Args:
            property_coords: Property boundary coordinates

        Returns:
            (lon, lat) tuple for entry point
        """
        # Pick a random edge of the polygon
        edge_idx = random.randint(0, len(property_coords) - 2)

        # Point along the edge
        p1 = property_coords[edge_idx]
        p2 = property_coords[edge_idx + 1]

        t = random.uniform(0.3, 0.7)  # Avoid corners
        entry_lon = p1[0] + t * (p2[0] - p1[0])
        entry_lat = p1[1] + t * (p2[1] - p1[1])

        return (entry_lon, entry_lat)

    def create_kml_file(
        self,
        site_name: str,
        property_coords: List[Tuple[float, float]],
        exclusion_zones: List[Dict],
        entry_point: Tuple[float, float],
        contours: List[Dict]
    ) -> str:
        """
        Create a KML file for the site.

        Args:
            site_name: Name of the site
            property_coords: Property boundary coordinates
            exclusion_zones: List of exclusion zone data
            entry_point: Property entry point coordinates
            contours: Topographic contours

        Returns:
            Path to created KML file
        """
        # Create KML root
        kml = ET.Element('kml', xmlns='http://www.opengis.net/kml/2.2')
        document = ET.SubElement(kml, 'Document')

        # Add name
        name_elem = ET.SubElement(document, 'name')
        name_elem.text = site_name

        # Define styles
        # Property boundary style
        style = ET.SubElement(document, 'Style', id='propertyStyle')
        linestyle = ET.SubElement(style, 'LineStyle')
        ET.SubElement(linestyle, 'color').text = 'ffff0000'  # Blue
        ET.SubElement(linestyle, 'width').text = '3'
        polystyle = ET.SubElement(style, 'PolyStyle')
        ET.SubElement(polystyle, 'color').text = '64ff0000'  # Blue with transparency

        # Exclusion zone style
        style = ET.SubElement(document, 'Style', id='exclusionStyle')
        linestyle = ET.SubElement(style, 'LineStyle')
        ET.SubElement(linestyle, 'color').text = 'ff0000ff'  # Red
        polystyle = ET.SubElement(style, 'PolyStyle')
        ET.SubElement(polystyle, 'color').text = '640000ff'  # Red with transparency

        # Entry point style
        style = ET.SubElement(document, 'Style', id='entryStyle')
        iconstyle = ET.SubElement(style, 'IconStyle')
        ET.SubElement(iconstyle, 'color').text = 'ff00ff00'  # Green

        # Contour style
        style = ET.SubElement(document, 'Style', id='contourStyle')
        linestyle = ET.SubElement(style, 'LineStyle')
        ET.SubElement(linestyle, 'color').text = 'ff0080ff'  # Brown
        ET.SubElement(linestyle, 'width').text = '1'

        # Property boundary placemark
        placemark = ET.SubElement(document, 'Placemark')
        ET.SubElement(placemark, 'name').text = 'Property Boundary'
        ET.SubElement(placemark, 'styleUrl').text = '#propertyStyle'
        polygon = ET.SubElement(placemark, 'Polygon')
        outer_boundary = ET.SubElement(polygon, 'outerBoundaryIs')
        linear_ring = ET.SubElement(outer_boundary, 'LinearRing')
        coords_str = ' '.join([f'{lon},{lat},0' for lon, lat in property_coords])
        ET.SubElement(linear_ring, 'coordinates').text = coords_str

        # Exclusion zones
        for i, zone in enumerate(exclusion_zones):
            placemark = ET.SubElement(document, 'Placemark')
            ET.SubElement(placemark, 'name').text = f"Exclusion Zone {i+1} - {zone['type']}"
            ET.SubElement(placemark, 'description').text = f"Type: {zone['type']}, Buffer: {zone['buffer_meters']}m"
            ET.SubElement(placemark, 'styleUrl').text = '#exclusionStyle'
            polygon = ET.SubElement(placemark, 'Polygon')
            outer_boundary = ET.SubElement(polygon, 'outerBoundaryIs')
            linear_ring = ET.SubElement(outer_boundary, 'LinearRing')
            coords_str = ' '.join([f'{lon},{lat},0' for lon, lat in zone['coordinates']])
            ET.SubElement(linear_ring, 'coordinates').text = coords_str

        # Entry point
        placemark = ET.SubElement(document, 'Placemark')
        ET.SubElement(placemark, 'name').text = 'Property Entry'
        ET.SubElement(placemark, 'styleUrl').text = '#entryStyle'
        point = ET.SubElement(placemark, 'Point')
        ET.SubElement(point, 'coordinates').text = f'{entry_point[0]},{entry_point[1]},0'

        # Contours folder
        folder = ET.SubElement(document, 'Folder')
        ET.SubElement(folder, 'name').text = 'Topographic Contours'
        for contour in contours:
            if len(contour["coordinates"]) > 1:
                placemark = ET.SubElement(folder, 'Placemark')
                ET.SubElement(placemark, 'name').text = f"{contour['elevation']:.1f}m"
                ET.SubElement(placemark, 'styleUrl').text = '#contourStyle'
                linestring = ET.SubElement(placemark, 'LineString')
                coords_str = ' '.join([f'{lon},{lat},0' for lon, lat in contour['coordinates']])
                ET.SubElement(linestring, 'coordinates').text = coords_str

        # Save KML
        kml_path = self.output_dir / f"{site_name}.kml"

        # Pretty print XML
        xml_str = minidom.parseString(ET.tostring(kml)).toprettyxml(indent="  ")
        with open(kml_path, 'w') as f:
            f.write(xml_str)

        return str(kml_path)

    def create_geojson_file(
        self,
        site_name: str,
        property_coords: List[Tuple[float, float]],
        exclusion_zones: List[Dict],
        entry_point: Tuple[float, float],
        elevation_data: Dict
    ) -> str:
        """
        Create a GeoJSON file for the site.

        Args:
            site_name: Name of the site
            property_coords: Property boundary coordinates
            exclusion_zones: List of exclusion zone data
            entry_point: Property entry point coordinates
            elevation_data: Elevation grid data

        Returns:
            Path to created GeoJSON file
        """
        features = []

        # Property boundary
        features.append({
            "type": "Feature",
            "properties": {
                "name": "Property Boundary",
                "type": "property"
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [property_coords]
            }
        })

        # Exclusion zones
        for i, zone in enumerate(exclusion_zones):
            features.append({
                "type": "Feature",
                "properties": {
                    "name": f"Exclusion Zone {i+1}",
                    "type": "exclusion",
                    "zone_type": zone["type"],
                    "buffer_meters": zone["buffer_meters"]
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [zone["coordinates"]]
                }
            })

        # Entry point
        features.append({
            "type": "Feature",
            "properties": {
                "name": "Property Entry",
                "type": "entry"
            },
            "geometry": {
                "type": "Point",
                "coordinates": entry_point
            }
        })

        geojson = {
            "type": "FeatureCollection",
            "features": features
        }

        geojson_path = self.output_dir / f"{site_name}.geojson"
        with open(geojson_path, 'w') as f:
            json.dump(geojson, f, indent=2)

        return str(geojson_path)

    def create_terrain_metadata(
        self,
        site_name: str,
        elevation_data: Dict,
        property_coords: List[Tuple[float, float]]
    ) -> str:
        """
        Create metadata JSON file with terrain metrics.

        Args:
            site_name: Name of the site
            elevation_data: Elevation grid data
            property_coords: Property boundary coordinates

        Returns:
            Path to created metadata file
        """
        elevation_grid = np.array(elevation_data["elevation_grid"])

        # Calculate terrain metrics
        # Slope (simplified calculation)
        slope_y, slope_x = np.gradient(elevation_grid)
        slope_magnitude = np.sqrt(slope_x**2 + slope_y**2)

        # Aspect (direction of slope)
        aspect = np.arctan2(slope_y, slope_x)

        metadata = {
            "site_name": site_name,
            "terrain_type": elevation_data["terrain_type"],
            "elevation_stats": {
                "min_meters": float(np.min(elevation_grid)),
                "max_meters": float(np.max(elevation_grid)),
                "mean_meters": float(np.mean(elevation_grid)),
                "std_dev_meters": float(np.std(elevation_grid))
            },
            "slope_stats": {
                "min_percent": float(np.min(slope_magnitude) * 100),
                "max_percent": float(np.max(slope_magnitude) * 100),
                "mean_percent": float(np.mean(slope_magnitude) * 100),
                "std_dev_percent": float(np.std(slope_magnitude) * 100)
            },
            "aspect_stats": {
                "mean_degrees": float(np.degrees(np.mean(aspect))),
                "predominant_direction": self._get_cardinal_direction(np.degrees(np.mean(aspect)))
            },
            "property_area_acres": self._calculate_polygon_area(property_coords)
        }

        metadata_path = self.output_dir / f"{site_name}_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)

        return str(metadata_path)

    def _get_cardinal_direction(self, degrees: float) -> str:
        """Convert degrees to cardinal direction."""
        directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        idx = int((degrees + 22.5) / 45) % 8
        return directions[idx]

    def _calculate_polygon_area(self, coords: List[Tuple[float, float]]) -> float:
        """Calculate approximate area of polygon in acres."""
        poly = Polygon(coords)
        # Area in square degrees (very approximate)
        area_sq_deg = poly.area
        # Convert to acres (very rough approximation)
        # 1 square degree ≈ 12,365 km² at equator
        # This is simplified and not accurate for all latitudes
        area_acres = area_sq_deg * 12365 * 1000000 / 4047
        return float(area_acres)

    def generate_site(
        self,
        site_name: str,
        center_lat: float,
        center_lon: float,
        size_acres: float,
        terrain_type: str = "rolling"
    ) -> Dict[str, str]:
        """
        Generate a complete synthetic site with all data files.

        Args:
            site_name: Name of the site
            center_lat: Latitude of site center
            center_lon: Longitude of site center
            size_acres: Size of property in acres
            terrain_type: Type of terrain

        Returns:
            Dictionary with paths to created files
        """
        print(f"Generating site: {site_name}")

        # Generate property boundary
        property_coords = self.generate_property_boundary(
            center_lat, center_lon, size_acres, irregular=True
        )

        # Generate exclusion zones
        exclusion_zones = self.generate_exclusion_zones(property_coords, num_zones=random.randint(2, 5))

        # Generate elevation data
        elevation_data = self.generate_terrain_elevation(
            property_coords,
            base_elevation=random.uniform(50, 500),
            terrain_type=terrain_type
        )

        # Generate contours
        contours = self.generate_contours(elevation_data, interval=5.0)

        # Generate entry point
        entry_point = self.generate_property_entry(property_coords)

        # Create files
        kml_path = self.create_kml_file(
            site_name, property_coords, exclusion_zones, entry_point, contours
        )

        geojson_path = self.create_geojson_file(
            site_name, property_coords, exclusion_zones, entry_point, elevation_data
        )

        metadata_path = self.create_terrain_metadata(
            site_name, elevation_data, property_coords
        )

        print(f"  ✓ Created KML: {kml_path}")
        print(f"  ✓ Created GeoJSON: {geojson_path}")
        print(f"  ✓ Created Metadata: {metadata_path}")

        return {
            "kml": kml_path,
            "geojson": geojson_path,
            "metadata": metadata_path
        }


def main():
    """Main function to generate synthetic data."""
    parser = argparse.ArgumentParser(
        description="Generate synthetic geospatial data for MVP+ Site Layouts"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./synthetic_data",
        help="Output directory for generated files"
    )
    parser.add_argument(
        "--num-sites",
        type=int,
        default=5,
        help="Number of synthetic sites to generate"
    )

    args = parser.parse_args()

    generator = SyntheticDataGenerator(output_dir=args.output_dir)

    # Define diverse test sites
    terrain_types = ["flat", "rolling", "hilly", "mountainous"]

    # Base locations across different regions (US-based examples)
    base_locations = [
        (39.7392, -104.9903),  # Colorado
        (36.7783, -119.4179),  # California
        (30.2672, -97.7431),   # Texas
        (47.6062, -122.3321),  # Washington
        (35.7796, -78.6382),   # North Carolina
    ]

    summary = {
        "generation_timestamp": str(np.datetime64('now')),
        "num_sites": args.num_sites,
        "output_directory": args.output_dir,
        "sites": []
    }

    print(f"\n{'='*60}")
    print(f"Generating {args.num_sites} synthetic sites...")
    print(f"{'='*60}\n")

    for i in range(args.num_sites):
        site_name = f"site_{i+1:03d}"

        # Use predefined locations or generate random nearby locations
        if i < len(base_locations):
            center_lat, center_lon = base_locations[i]
        else:
            # Add some variation to existing locations
            base_idx = i % len(base_locations)
            center_lat = base_locations[base_idx][0] + random.uniform(-2, 2)
            center_lon = base_locations[base_idx][1] + random.uniform(-2, 2)

        size_acres = random.uniform(50, 500)
        terrain_type = random.choice(terrain_types)

        files = generator.generate_site(
            site_name,
            center_lat,
            center_lon,
            size_acres,
            terrain_type
        )

        summary["sites"].append({
            "name": site_name,
            "center_lat": center_lat,
            "center_lon": center_lon,
            "size_acres": size_acres,
            "terrain_type": terrain_type,
            "files": files
        })

        print()

    # Save summary
    summary_path = Path(args.output_dir) / "generation_summary.json"
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)

    print(f"{'='*60}")
    print(f"Generation Complete!")
    print(f"{'='*60}")
    print(f"Total sites generated: {args.num_sites}")
    print(f"Output directory: {args.output_dir}")
    print(f"Summary file: {summary_path}")
    print(f"\nFiles per site:")
    print(f"  - KML (property, exclusions, contours)")
    print(f"  - GeoJSON (geometric data)")
    print(f"  - JSON (terrain metadata)")
    print()


if __name__ == "__main__":
    main()
