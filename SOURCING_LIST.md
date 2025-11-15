# Sourcing List for MVP+ Site Layouts Project

## 1. Development Tools & Frameworks

### Programming Language
- **Python 3.9+** - Primary language for geospatial processing and AI
- **Node.js/TypeScript** - For web interface (if applicable)

### Geospatial Libraries & Tools
- **GDAL/OGR** (Open Source) - Geospatial Data Abstraction Library for reading KMZ/KML
- **Shapely** - Geometric operations and spatial analysis
- **GeoPandas** - Dataframe operations with geospatial data
- **Fiona** - File I/O for geographic data
- **Rasterio** - Reading and writing raster data formats
- **PyProj** - Cartographic projections and coordinate transformations
- **Folium** or **Leaflet.js** - Interactive map visualization
- **Simplekml** - Creating KML/KMZ files for export

### AI/Optimization Frameworks
- **Scikit-learn** - Machine learning utilities
- **SciPy** - Optimization algorithms (scipy.optimize)
- **OR-Tools** (Google) - Constraint programming and optimization
- **NetworkX** - Graph algorithms for road network generation
- **PyTorch** or **TensorFlow** - Deep learning (if needed for advanced optimization)
- **DEAP** - Distributed Evolutionary Algorithms (for genetic algorithms)

### Terrain Analysis
- **RichDEM** - High-performance terrain analysis
- **WhiteboxTools** - Geospatial analysis tools
- **PyDEM** - Digital Elevation Model processing

### File Format Handling
- **zipfile** (Python built-in) - For KMZ extraction
- **lxml** - XML/KML parsing
- **GeoPandas** - GeoJSON handling
- **ReportLab** or **matplotlib** - PDF report generation

## 2. Data Sources (Open Source/Public)

### Topographic Data
- **USGS National Map** - Digital Elevation Models (DEMs)
  - URL: https://apps.nationalmap.gov/downloader/
- **OpenTopography** - High-resolution topography data
  - URL: https://opentopography.org/
- **SRTM (Shuttle Radar Topography Mission)** - Global elevation data
  - URL: https://www.usgs.gov/centers/eros/science/usgs-eros-archive-digital-elevation-shuttle-radar-topography-mission-srtm

### Geospatial Boundaries
- **OpenStreetMap** - Property boundaries, roads, infrastructure
  - URL: https://www.openstreetmap.org/
- **US Census Bureau TIGER/Line** - Administrative boundaries
  - URL: https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html

### Regulatory & Environmental Data
- **EPA Environmental Dataset Gateway** - Environmental constraints
  - URL: https://edg.epa.gov/
- **FEMA Flood Maps** - Flood zone data
  - URL: https://www.fema.gov/flood-maps
- **Protected Areas Database** - Conservation areas
  - URL: https://www.usgs.gov/programs/gap-analysis-project/science/pad-us-data-overview

### Sample Test Data
- Create synthetic KML/KMZ files using:
  - Google Earth (free version) for creating test parcels
  - QGIS (open source) for generating mock property boundaries

## 3. APIs & External Services

### Geospatial APIs
- **Overpass API** - Query OpenStreetMap data
  - URL: https://overpass-api.de/
- **USGS Elevation Point Query Service**
  - URL: https://nationalmap.gov/epqs/
- **Google Earth Engine** (free for research/non-commercial)
  - URL: https://earthengine.google.com/

### Regulatory APIs
- **EPA ECHO API** - Environmental compliance data
  - URL: https://echo.epa.gov/tools/web-services
- **USDA Web Soil Survey API** - Soil data
  - URL: https://websoilsurvey.nrcs.usda.gov/

## 4. Development Infrastructure

### Version Control
- **Git** - Version control system
- **GitHub/GitLab** - Code repository hosting

### Testing Frameworks
- **pytest** - Python testing framework
- **pytest-cov** - Code coverage reporting
- **unittest.mock** - Mocking external dependencies

### CI/CD
- **GitHub Actions** - Automated testing and deployment
- **Docker** - Containerization for consistent environments

### Documentation
- **Sphinx** - Python documentation generator
- **MkDocs** - Project documentation site
- **Mermaid** - Diagrams and flowcharts

## 5. Computational Resources

### Local Development
- **Minimum**: 16GB RAM, 4-core CPU, 50GB storage
- **Recommended**: 32GB RAM, 8-core CPU, 100GB SSD storage
- **GPU**: Optional for advanced AI optimization

### Cloud Computing (if needed)
- **AWS Free Tier** or **Google Cloud Free Tier** - Initial testing
- **Compute**: EC2/Compute Engine for processing
- **Storage**: S3/Cloud Storage for datasets

## 6. GIS Desktop Software (Optional, for Testing)

- **QGIS** (Open Source) - Desktop GIS for data validation and testing
  - URL: https://qgis.org/
- **Google Earth Pro** (Free) - Viewing and creating KML/KMZ files
  - URL: https://www.google.com/earth/versions/

## 7. Design & UI Tools

### Frontend Framework (if web-based)
- **React** or **Vue.js** - UI framework
- **Leaflet.js** - Interactive mapping
- **D3.js** - Data visualization
- **Tailwind CSS** or **Material-UI** - Styling

### Prototyping
- **Figma** (Free tier) - UI/UX design mockups
- **Excalidraw** - Quick wireframes and diagrams

## 8. Security & Validation Tools

- **python-magic** - File type validation
- **bleach** - Input sanitization
- **bandit** - Security linting for Python
- **safety** - Check dependencies for known vulnerabilities

## 9. Sample Datasets to Create

### Test Cases Needed
1. **Simple rectangular parcel** (flat terrain)
2. **Irregularly shaped parcel** (moderate slopes)
3. **Complex parcel** with exclusion zones (steep terrain)
4. **Large-scale site** (100+ acres)
5. **Constrained site** with wetlands/protected areas

### Data Formats
- KML/KMZ property boundaries
- GeoTIFF elevation rasters
- Shapefile exclusion zones
- JSON configuration files

## 10. Knowledge Resources

### Documentation
- **GDAL/OGR Documentation**: https://gdal.org/
- **Shapely Manual**: https://shapely.readthedocs.io/
- **KML Reference**: https://developers.google.com/kml/documentation/kmlreference
- **Optimization Algorithm Papers**: Research genetic algorithms, simulated annealing

### Tutorials & Courses
- **Automating GIS Processes** (University of Helsinki - Free)
  - URL: https://autogis-site.readthedocs.io/
- **Python for Geospatial Analysis** - Various online resources

## Priority Order for Initial Setup

### Phase 1: Immediate (Week 1)
1. Install Python 3.9+ and pip
2. Set up virtual environment
3. Install GDAL, Shapely, GeoPandas
4. Download sample USGS DEM data
5. Create test KML files in Google Earth

### Phase 2: Foundation (Week 2)
1. Set up Git repository
2. Install optimization libraries (OR-Tools, SciPy)
3. Set up testing framework (pytest)
4. Download regulatory data samples
5. Install QGIS for data validation

### Phase 3: Development Ready (Week 3)
1. Set up CI/CD pipeline
2. Configure API access (Overpass, USGS)
3. Create comprehensive test dataset library
4. Set up documentation framework
5. Install security scanning tools

## Estimated Costs

- **Development Tools**: $0 (all open source)
- **Data Sources**: $0 (public datasets)
- **Cloud Services**: $0-50/month (if using free tiers initially)
- **Computational Resources**: Use local development initially
- **Total Initial Investment**: $0-50/month

All resources listed are either open source, publicly available, or offer free tiers suitable for MVP development.
