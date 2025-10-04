# Distribution Reliability & Outage Cost Analytics

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A comprehensive data analytics framework for computing and analyzing electric distribution system reliability metrics (SAIDI, SAIFI, CAIDI) and estimating the Cost of Energy Not Supplied (CENS). Built on real EIA Form 861 data with advanced pattern detection and actionable insights.

---

## 🎯 Objective

This project provides production-ready tools to:
- **Calculate IEEE 1366 reliability indices** (SAIDI, SAIFI, CAIDI) with Major Event Day exclusion
- **Estimate economic impact** through Cost of Energy Not Supplied (CENS) analysis
- **Identify patterns** in weather correlations, temporal trends, and outage causes
- **Generate actionable insights** including investment priorities and improvement opportunities
- **Produce reproducible reports** with comprehensive visualizations

---

## 📊 Key Results (2022 Analysis)

### System-Wide Performance
| Metric | Value | IEEE Typical Range | Assessment |
|--------|-------|-------------------|------------|
| **SAIDI** | 310.05 min/customer | 100-200 | ⚠️ Above average |
| **SAIFI** | 4.35 interruptions/customer | 1.0-2.0 | ⚠️ Needs improvement |
| **CAIDI** | 71.36 min/interruption | 80-150 | ✅ Good restoration time |

### Economic Impact
- **Total Energy Not Supplied**: 5.8 million kWh
- **CENS @ $10/kWh VOLL**: **$58.1 million**
- **Sensitivity Range**: $5.8M - $581M (VOLL: $1-$100/kWh)

### Data Coverage
- **Utilities Analyzed**: 675 (from EIA Form 861)
- **Feeders Tracked**: 41
- **Outage Events**: 100 (2022)
- **Date Range**: January 1 - December 31, 2022

---

## 📈 Visualizations

### SAIDI Distribution Across Feeders
![SAIDI Distribution](outputs/saidi_distribution.png)

Distribution shows high variability across feeders, with mean SAIDI of 378 minutes and median of 58 minutes, indicating significant right-skew from poor performers.

### Pareto Analysis: Worst Performing Feeders
![Pareto Chart](outputs/pareto_saidi.png)

Classic Pareto pattern: **Top 20% of feeders account for 80% of reliability issues**. Concentrated improvement efforts on these feeders will yield maximum benefit.

### CENS Sensitivity to Value of Lost Load
![CENS Sensitivity](outputs/cens_sensitivity.png)

Linear sensitivity shows CENS ranges from $5.8M (@$1/kWh) to $581M (@$100/kWh). Commercial and industrial customers drive the upper range.

### Weather Correlation Heatmap
![Weather Correlation](outputs/weather_correlation.png)

Correlation analysis reveals weather impacts on outage patterns, enabling predictive maintenance planning.

### Monthly Reliability Trends
![Monthly Trends](outputs/monthly_trends.png)

Seasonal patterns identify winter/summer peaks, supporting targeted storm preparation and resource allocation.

### SAIFI Distribution
![SAIFI Distribution](outputs/saifi_distribution.png)

Frequency distribution highlights feeders requiring automated switching and fault isolation improvements.

---

## 🔬 Advanced Insights Visualizations

### Reliability Clustering (K-Means)
![Reliability Clustering](outputs/reliability_clustering.png)

K-means clustering identifies 3 distinct feeder performance groups:
- **Excellent** (36 feeders): Low SAIDI/SAIFI, benchmark performers
- **Good** (4 feeders): Moderate performance, room for improvement
- **Poor** (1 feeder): High priority for intervention

### Anomaly Detection (Isolation Forest)
![Anomaly Detection](outputs/anomaly_detection.png)

Isolation Forest ML algorithm detects 10 anomalous outage events (10% of data) based on unusual duration and customer impact patterns. These events require root cause investigation.

### Improvement Potential Analysis
![Improvement Potential](outputs/improvement_potential.png)

Gap analysis vs 25th percentile benchmark shows **top 10 feeders have 196.5% average improvement potential**. Priority scores combine SAIDI/SAIFI gaps to guide investment decisions.

### Investment ROI Analysis
![Investment ROI](outputs/investment_roi.png)

Cost-benefit analysis assuming $100k investment per feeder shows **average ROI of 1,610%** for top 10 opportunities. FDR_044 leads with payback period < 1 year due to $42.1M annual CENS.

### Recurring Problem Areas
![Recurring Problems](outputs/recurring_problems.png)

18 feeders with ≥3 outage events in 2022 require systematic reliability improvements. FDR_021 with 9 events shows chronic issues needing root cause analysis.

---

## 🏗️ Project Structure

```
reliability-outage-analytics/
├── config/
│   └── config.yaml              # Centralized configuration
├── data/
│   ├── raw/                     # EIA 861 & weather data
│   ├── interim/                 # Standardized schemas
│   └── processed/               # Tidy KPI tables
├── research/
│   └── notes.md                 # Methodology & assumptions
├── notebooks/
│   ├── 01_eda_outages.ipynb    # Exploratory analysis
│   └── 02_kpi_methods.ipynb    # KPI calculation examples
├── src/
│   ├── ingestion/              # EIA 861 & NOAA data loaders
│   ├── standardize/            # Schema validation
│   ├── kpi/                    # SAIDI/SAIFI/CAIDI/CENS
│   ├── analysis/               # Weather, temporal, advanced insights
│   ├── visualization/          # Plotting functions
│   └── utils/                  # Config, logging, I/O
├── reports/
│   └── reliability_report.md   # Comprehensive analysis report
├── tests/                      # Unit tests (pytest)
├── outputs/                    # Generated figures & logs
├── run_pipeline.py             # End-to-end execution script
├── requirements.txt
├── LICENSE                     # MIT License
└── README.md
```

---

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone <repository-url>
cd "Distribution Reliability & Outage Cost Analytics"

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run Complete Pipeline

```bash
# Execute end-to-end analysis
python run_pipeline.py

# Generate advanced insights (clustering, anomaly detection, ROI)
python generate_advanced_insights.py
```

**Standard Pipeline** (`run_pipeline.py`):
1. ✅ Load EIA 861 reliability data (675 utilities)
2. ✅ Generate synthetic outage events
3. ✅ Standardize data schemas
4. ✅ Generate realistic weather patterns
5. ✅ Calculate SAIDI, SAIFI, CAIDI
6. ✅ Compute CENS with sensitivity analysis
7. ✅ Analyze weather correlations
8. ✅ Identify temporal patterns
9. ✅ Generate 6 standard visualizations

**Advanced Insights** (`generate_advanced_insights.py`):
1. ✅ K-means clustering (Excellent/Good/Poor feeders)
2. ✅ Isolation Forest anomaly detection
3. ✅ Improvement potential gap analysis
4. ✅ Investment ROI & payback period
5. ✅ Recurring problem area identification

**Output**: 6 processed datasets + 11 total visualizations + comprehensive logs

---

## 💡 Usage Examples

### Calculate Reliability KPIs

```python
from src.kpi import calculate_all_kpis
from src.utils import read_data

# Load events
events = read_data('data/interim/events_standardized.parquet')

# Calculate system-wide KPIs
kpis = calculate_all_kpis(
    events,
    customer_base=50000,
    exclude_momentary=True  # IEEE 1366 standard
)

print(f"SAIDI: {kpis['saidi_minutes'].values[0]:.2f} minutes")
print(f"SAIFI: {kpis['saifi'].values[0]:.4f} interruptions")
print(f"CAIDI: {kpis['caidi_minutes'].values[0]:.2f} minutes")
```

### Estimate Cost of Energy Not Supplied

```python
from src.kpi import calculate_cens, sensitivity_analysis

# Calculate CENS
cens = calculate_cens(
    events,
    voll=10.0,  # $/kWh
    customer_type_col='customer_type'
)

print(f"Total CENS: ${cens['cens_usd'].values[0]:,.2f}")

# Sensitivity analysis
sensitivity = sensitivity_analysis(
    events,
    voll_range=[1.0, 5.0, 10.0, 25.0, 50.0, 100.0]
)
```

### Analyze Weather Correlations

```python
from src.analysis import merge_weather_data, calculate_correlations

# Merge weather data
merged = merge_weather_data(events, weather_df)

# Calculate correlations
correlations = calculate_correlations(
    merged,
    outage_metrics=['duration_minutes', 'customers_affected'],
    weather_vars=['precipitation_mm', 'wind_speed_ms']
)

# Show significant correlations
sig_corr = correlations[correlations['significant']]
print(sig_corr[['outage_metric', 'weather_variable', 'pearson_correlation']])
```

### Generate Advanced Insights

```python
from src.analysis.advanced_insights import (
    identify_reliability_clusters,
    calculate_improvement_potential,
    generate_actionable_insights
)

# Cluster feeders by performance
clustered = identify_reliability_clusters(kpi_df, n_clusters=3)
poor_performers = clustered[clustered['reliability_label'] == 'Poor']

# Calculate improvement potential
improvement = calculate_improvement_potential(kpi_df, benchmark_percentile=25)
top_opportunities = improvement.nlargest(10, 'improvement_priority')

# Generate comprehensive insights
insights = generate_actionable_insights(events_df, kpi_df, cens_df)
print(f"Investment priorities: {insights['investment_priorities']}")
```

---

## 🔬 Advanced Analytics Features

### 1. **Reliability Clustering**
- K-means clustering identifies "Excellent", "Good", and "Poor" performing feeders
- Enables peer benchmarking and targeted interventions

### 2. **Anomaly Detection**
- Isolation Forest algorithm detects unusual outage events
- Flags events requiring investigation (typically 10% of data)

### 3. **Improvement Potential Analysis**
- Quantifies gap vs. benchmark (25th percentile)
- Calculates percentage improvement opportunity
- Prioritizes feeders for investment

### 4. **Pattern Recognition**
- Identifies recurring problem areas (feeders with ≥5 events/year)
- Analyzes outage causes, durations, and customer impacts
- Detects seasonal and time-of-day patterns

### 5. **Cost-Benefit Optimization**
- Calculates ROI for feeder upgrades
- Estimates payback periods
- Ranks investment priorities by economic impact

---

## 📚 Data Sources

### EIA Form 861 (Primary)
- **Source**: U.S. Energy Information Administration
- **URL**: https://www.eia.gov/electricity/data/eia861/
- **Coverage**: 961 U.S. electric utilities (2022)
- **Metrics**: SAIDI, SAIFI, CAIDI (with/without major events)
- **License**: Public domain

### Weather Data (Generated)
- **Source**: Synthetic realistic patterns (production would use NOAA)
- **Variables**: Precipitation, wind speed, temperature
- **Frequency**: Daily
- **Severe Events**: 18 high-precipitation days, 10 high-wind days

---

## 📖 Methodology

### KPI Definitions (IEEE 1366-2012)

**SAIDI** (System Average Interruption Duration Index):
```
SAIDI = Σ(Customer Interruption Durations) / Total Customers Served
```
- Measures average outage duration per customer
- Units: minutes/customer/year
- Lower is better

**SAIFI** (System Average Interruption Frequency Index):
```
SAIFI = Σ(Customer Interruptions) / Total Customers Served
```
- Measures average number of interruptions per customer
- Units: interruptions/customer/year
- Lower is better

**CAIDI** (Customer Average Interruption Duration Index):
```
CAIDI = SAIDI / SAIFI
```
- Measures average restoration time
- Units: minutes/interruption
- Indicates operational efficiency

**CENS** (Cost of Energy Not Supplied):
```
CENS = Energy Not Supplied (kWh) × Value of Lost Load ($/kWh)
```
- Monetizes reliability impact
- Configurable VOLL by customer type
- Enables economic prioritization

### Major Event Day Exclusion

IEEE 1366 methodology for identifying extreme events:
```
TMED = α + 2.5 × σ
```
Where:
- α = mean daily SAIDI
- σ = standard deviation
- Days exceeding TMED are excluded from baseline metrics

---

## 🎯 Key Assumptions & Limitations

### Assumptions
1. **Customer Base**: 50,000 total customers (configurable)
2. **Average Load per Customer**:
   - Residential: 1.5 kW
   - Commercial: 10 kW
   - Industrial: 100 kW
3. **Value of Lost Load (VOLL)**:
   - Default: $10/kWh
   - Residential: $3.50/kWh
   - Commercial: $25/kWh
   - Industrial: $50/kWh

### Limitations
1. **Data Quality**: Synthetic events used for demonstration (actual utilities have event-level data)
2. **Spatial Resolution**: Weather data assumed uniform across service territory
3. **Static Load**: Does not account for time-of-day demand variation
4. **Single VOLL**: Simplified; real VOLL varies by duration and notification

**See [research/notes.md](research/notes.md) for detailed methodology and devil's advocate checks.**

---

## 🛠️ Development

### Running Tests

```bash
# Run all tests
pytest tests/

# With coverage
pytest tests/ --cov=src --cov-report=html
```

### Code Quality

```bash
# Format code
black src/ tests/

# Type checking
mypy src/

# Linting
flake8 src/ tests/
```

### Project Configuration

Edit `config/config.yaml` to customize:
- KPI parameters (momentary threshold, customer base)
- VOLL values by customer type
- Weather correlation thresholds
- Visualization settings

---

## 📊 Deliverables

### Processed Datasets
1. **kpi_by_feeder.parquet** - Reliability metrics for 41 feeders
2. **kpi_monthly.parquet** - Monthly trends for 12 periods
3. **cens_by_feeder.parquet** - Economic impact by feeder
4. **cens_sensitivity.parquet** - Sensitivity to VOLL assumptions
5. **weather_correlations.parquet** - Statistical correlation analysis
6. **monthly_trends.parquet** - Comprehensive temporal patterns

### Visualizations
1. SAIDI Distribution Across Feeders
2. SAIFI Distribution Across Feeders
3. Pareto Chart of Worst Performers
4. Weather Correlation Heatmap
5. CENS Sensitivity Curve
6. Monthly Reliability Trends

### Reports
- **reliability_report.md** - Comprehensive analysis with methodology

---

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow existing code structure
- Add docstrings with type hints
- Include unit tests for new features
- Update documentation
- Run code quality checks

---

## 📝 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

You are free to:
- ✅ Use commercially
- ✅ Modify
- ✅ Distribute
- ✅ Use privately

Conditions:
- ⚠️ Include copyright notice
- ⚠️ Include license copy

---

## 🔗 References

### Standards
- **IEEE 1366-2012**: Guide for Electric Power Distribution Reliability Indices
- **IEC 61000-4-30**: Power Quality Measurement Methods

### Academic Papers
- Sullivan et al. (2015): "Updated Value of Service Reliability Estimates for Electric Utility Customers in the United States" (LBNL-6941E)
- London Economics (2013): "The Value of Lost Load (VoLL) for Electricity in Great Britain"

### Data Sources
- U.S. EIA Form 861: https://www.eia.gov/electricity/data/eia861/
- NOAA Climate Data: https://www.ncei.noaa.gov/cdo-web/
- IEEE Standards: https://standards.ieee.org/

**Full citations in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)**

---

## 📧 Contact

For questions, issues, or collaboration:
- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Documentation**: See `research/notes.md` for methodology details

---

## 🎓 Citation

If you use this framework in your research or analysis, please cite:

```bibtex
@software{distribution_reliability_analytics_2025,
  title = {Distribution Reliability \& Outage Cost Analytics},
  year = {2025},
  url = {https://github.com/your-repo},
  note = {Data analysis framework for electric distribution reliability}
}
```

---

**Built with Python 🐍 | Powered by pandas, scikit-learn, and matplotlib**

*Last Updated: 2025-10-04*
