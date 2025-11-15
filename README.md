# MVP+ Site Layouts - Synthetic Data Generator

This project generates synthetic geospatial data for testing the MVP+ Site Layouts tool, which automates real estate due diligence for energy infrastructure projects.

## Overview

The synthetic data generator creates realistic test data including:

- **Property Boundaries**: KML/KMZ files with irregular property shapes
- **Topographic Data**: Elevation contours and terrain metrics
- **Exclusion Zones**: Protected areas, wetlands, flood zones, etc.
- **Property Entry Points**: Site access locations
- **Terrain Metrics**: Slope, aspect, and elevation differentials

## Installation

1. Install Python 3.8 or higher

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Generate 5 synthetic sites with default settings:
```bash
python generate_synthetic_data.py
```

### Custom Options

```bash
python generate_synthetic_data.py --output-dir ./my_data --num-sites 10
```

### Command-Line Arguments

- `--output-dir`: Output directory for generated files (default: `./synthetic_data`)
- `--num-sites`: Number of synthetic sites to generate (default: `5`)

## Output Files

For each generated site, the script creates:

1. **`site_XXX.kml`**: KML file containing:
   - Property boundary polygon
   - Exclusion zones with type classifications
   - Property entry point
   - Topographic contour lines

2. **`site_XXX.geojson`**: GeoJSON file with:
   - Property geometry
   - Exclusion zone polygons with metadata
   - Entry point coordinates

3. **`site_XXX_metadata.json`**: JSON file with terrain analytics:
   - Elevation statistics (min, max, mean, std dev)
   - Slope analysis (as percentages)
   - Aspect/orientation data
   - Property area in acres

4. **`generation_summary.json`**: Summary of all generated sites

## Example Output Structure

```
synthetic_data/
├── generation_summary.json
├── site_001.kml
├── site_001.geojson
├── site_001_metadata.json
├── site_002.kml
├── site_002.geojson
├── site_002_metadata.json
└── ...
```

## Terrain Types

The generator creates sites with varying terrain characteristics:

- **Flat**: Minimal elevation change (±5m variation)
- **Rolling**: Gentle hills (±20m variation)
- **Hilly**: Moderate slopes (±50m variation)
- **Mountainous**: Steep terrain (±100m variation)

## Geographic Coverage

Synthetic sites are distributed across different US regions:
- Colorado (mountainous)
- California (varied)
- Texas (flat to rolling)
- Washington (hilly)
- North Carolina (rolling)

## Data Specifications

### Exclusion Zone Types

The generator includes various exclusion zone classifications:
- Wetlands
- Protected habitats
- Archaeological sites
- Flood zones
- Steep slope areas

Each exclusion zone includes:
- Polygon geometry
- Type classification
- Buffer distance (10-50 meters)

### Terrain Metrics

All sites include computed metrics:
- **Elevation**: Grid-based elevation data
- **Slope**: Calculated from elevation gradients
- **Aspect**: Cardinal direction of slope
- **Contours**: Generated at 5-meter intervals

## Use Cases

This synthetic data is designed for:

1. **Algorithm Testing**: Test site layout optimization algorithms
2. **UI Development**: Populate visualization interfaces
3. **Performance Testing**: Benchmark processing pipelines
4. **Integration Testing**: Validate data import/export workflows
5. **Documentation**: Create examples and tutorials

## Technical Details

### Coordinate System

- Uses WGS84 (EPSG:4326) geographic coordinates
- Latitude/longitude in decimal degrees

### Data Quality

- Property boundaries: 8-12 vertices for irregular shapes
- Elevation grids: 50x50 resolution
- Contour intervals: 5 meters
- Exclusion zones: 2-5 per site

## Contributing

When adding new features to the generator:

1. Maintain realistic geospatial relationships
2. Follow existing naming conventions
3. Update this README with new options
4. Test output files for validity

## Project Requirements

See [prd.md](./prd.md) for complete project requirements and specifications.

## License

This project is part of Pacifico Energy Group's MVP+ Site Layouts initiative.
