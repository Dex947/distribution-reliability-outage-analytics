# Acknowledgements & Data Sources

This document lists all data sources, licenses, and references used in this project.

## Data Sources

### Outage & Reliability Data

#### U.S. EIA Form 861
- **Source**: U.S. Energy Information Administration (EIA)
- **URL**: https://www.eia.gov/electricity/data/eia861/
- **Description**: Annual electric power industry data including reliability metrics (SAIDI, SAIFI, CAIDI)
- **Coverage**: U.S. electric utilities, annual data
- **License**: Public domain (U.S. government data)
- **Citation**:
  ```
  U.S. Energy Information Administration, "Form EIA-861 detailed data files",
  Available: https://www.eia.gov/electricity/data/eia861/
  ```

#### Ofgem Interruption Data (UK)
- **Source**: Office of Gas and Electricity Markets (Ofgem)
- **URL**: https://www.ofgem.gov.uk/data-portal/network-performance-data
- **Description**: Network performance data including customer interruptions and minutes lost
- **Coverage**: UK distribution network operators
- **License**: Open Government Licence v3.0
- **Notes**: Not yet integrated (placeholder for future expansion)

### Weather Data

#### NOAA Climate Data
- **Source**: National Oceanic and Atmospheric Administration
- **URL**: https://www.ncdc.noaa.gov/cdo-web/
- **Description**: Historical weather observations (precipitation, temperature, wind)
- **License**: Public domain (U.S. government data)
- **Citation**:
  ```
  NOAA National Centers for Environmental Information, "Climate Data Online",
  Available: https://www.ncdc.noaa.gov/cdo-web/
  ```

#### ECMWF ERA5 (Optional)
- **Source**: European Centre for Medium-Range Weather Forecasts
- **URL**: https://cds.climate.copernicus.eu/
- **Description**: Reanalysis weather data with global coverage
- **License**: Copernicus License (free for research)
- **Notes**: Alternative/supplementary weather data source

#### OPSD Weather Data (Europe)
- **Source**: Open Power System Data
- **URL**: https://open-power-system-data.org/
- **Description**: Weather data harmonized for European power systems
- **License**: Creative Commons Attribution 4.0
- **Notes**: For European utility analysis

## Methodology References

### IEEE Standards

#### IEEE 1366-2012
- **Title**: "IEEE Guide for Electric Power Distribution Reliability Indices"
- **Publisher**: Institute of Electrical and Electronics Engineers (IEEE)
- **Year**: 2012
- **Description**: Defines SAIDI, SAIFI, CAIDI, MAIFI, and Major Event Day exclusion methodology
- **DOI**: 10.1109/IEEESTD.2012.6209381
- **Notes**: Primary reference for reliability KPI definitions

### Regulatory Documents

#### CEER Benchmarking Report
- **Title**: "CEER Benchmarking Report on the Quality of Electricity and Gas Supply"
- **Organization**: Council of European Energy Regulators (CEER)
- **URL**: https://www.ceer.eu/
- **Description**: European regulatory approaches to reliability monitoring

#### U.S. DOE Grid Reliability
- **Source**: U.S. Department of Energy
- **URL**: https://www.energy.gov/oe/grid-modernization-and-smart-grid
- **Description**: Grid modernization and reliability resources

### Academic References

#### Value of Lost Load (VOLL)

1. **London Economics (2013)**
   - Title: "The Value of Lost Load (VoLL) for Electricity in Great Britain"
   - Client: Ofgem/DECC
   - Key Finding: VoLL ranges from £3-£16/kWh depending on customer type and duration
   - URL: https://www.gov.uk/government/publications

2. **Sullivan et al. (2015)**
   - Title: "Updated Value of Service Reliability Estimates for Electric Utility Customers in the United States"
   - Publisher: Lawrence Berkeley National Laboratory
   - Key Finding: U.S. average VOLL ~$30-90/kWh for commercial/industrial
   - Report: LBNL-6941E

3. **Leahy & Tol (2011)**
   - Title: "An estimate of the value of lost load for Ireland"
   - Journal: Energy Policy, Vol. 39, Issue 3
   - DOI: 10.1016/j.enpol.2010.11.025

#### Reliability Analysis Methods

1. **Billinton & Allan (1996)**
   - Title: "Reliability Evaluation of Power Systems"
   - Publisher: Springer
   - ISBN: 978-0-306-45259-8
   - Description: Foundational text on power system reliability

2. **Brown (2009)**
   - Title: "Electric Power Distribution Reliability"
   - Publisher: CRC Press
   - ISBN: 978-0-8493-7567-5
   - Description: Practical reliability engineering methods

## Software & Tools

### Python Libraries
- **pandas**: Data manipulation (BSD-3-Clause License)
- **numpy**: Numerical computing (BSD License)
- **scipy**: Statistical analysis (BSD License)
- **matplotlib**: Plotting (PSF License)
- **seaborn**: Statistical visualization (BSD License)

### Development Tools
- **Jupyter**: Interactive notebooks (BSD License)
- **pytest**: Testing framework (MIT License)
- **black**: Code formatting (MIT License)

## Assumptions & Limitations

Detailed assumptions are documented in `research/notes.md`, including:

1. **Customer Base Estimation**
   - Assumes uniform customer distribution per feeder (when actual data unavailable)
   - Uses regional averages from EIA data where specific values missing

2. **Average Load Assumptions**
   - Residential: 1.5 kW (based on typical U.S. household demand)
   - Commercial: 10 kW (small commercial average)
   - Industrial: 100 kW (light industrial average)
   - Source: EIA Electric Power Annual averages

3. **VOLL Values**
   - Default $10/kWh: Mid-range estimate for mixed customer base
   - Residential $3.50/kWh: Based on Sullivan et al. (2015)
   - Commercial $25/kWh: Based on London Economics (2013) adjusted
   - Industrial $50/kWh: Based on process interruption studies

4. **Data Quality**
   - Under-reporting bias: Small/momentary outages may be underreported
   - Outage cause attribution may be inconsistent across utilities
   - Weather data may not precisely match outage locations

## Data Usage Guidelines

### Citation
If using this analysis framework or methodology, please cite:
```
Distribution Reliability & Outage Cost Analytics Project
Available: [repository URL]
```

### Data Privacy
- No personally identifiable information (PII) is included
- All customer data is aggregated
- Geographic specificity limited to feeder/substation level

### Reproducibility
- All data sources are publicly available or can be substituted
- Configuration files allow adaptation to different datasets
- Sample data generation included for demonstration

## Updates & Versioning

This document should be updated when:
- New data sources are added
- Methodology references change
- Assumptions are modified
- Software dependencies are updated

**Last Updated**: 2025-10-04
**Project Version**: 0.1.0

## Contact for Data Issues

For questions about data sources or licensing:
- Open an issue in the repository
- Check original data source documentation
- Consult with legal/compliance team for commercial use
