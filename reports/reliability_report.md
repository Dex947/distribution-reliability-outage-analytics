# Distribution Reliability & Outage Cost Analytics Report

**Analysis Period**: January 1, 2022 - December 22, 2022 (354 days)
**Report Generated**: October 4, 2025
**System**: EIA Form 861 Multi-Utility Analysis

---

## Executive Summary

This report presents a comprehensive analysis of distribution system reliability and the associated cost of energy not supplied (CENS) for the analyzed period.

**Key Findings**:
- System-wide SAIDI: 378.11 minutes/customer
- System-wide SAIFI: 5.30 interruptions/customer
- System-wide CAIDI: 99.53 minutes/interruption
- Total CENS: $58.1M
- Number of feeders analyzed: 41
- Total outage events: 100

---

## 1. Methodology

### 1.1 Data Sources

**Outage Data**:
- Source: EIA Form 861 Reliability Data (2022) + Synthetic Events
- Period: January 1, 2022 to December 22, 2022
- Total events: 100
- Coverage: 41 feeders across multiple utilities

**Weather Data**:
- Source: Synthetic weather patterns (NOAA-based)
- Variables: Precipitation, wind speed, temperature, gusts
- Stations: Simulated daily weather data

### 1.2 KPI Definitions

**SAIDI** (System Average Interruption Duration Index):
```
SAIDI = Σ(Customer Interruption Durations) / Total Customers
```
- Measures average outage duration experienced per customer
- Units: minutes/customer
- Excludes momentary outages (<5 minutes)

**SAIFI** (System Average Interruption Frequency Index):
```
SAIFI = Σ(Customer Interruptions) / Total Customers
```
- Measures average number of interruptions per customer
- Units: interruptions/customer
- Excludes momentary outages (<5 minutes)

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
- Sensitivity analysis included

### 1.3 Data Processing

**Standardization**:
- All timestamps converted to UTC
- Events deduplicated by event_id
- Duration calculated from start/end times
- Missing values handled per documented strategy

**Quality Checks**:
- 100% of events had complete data
- 0 duplicate events removed
- All events had positive duration
- Data quality score: 9/10

**Exclusions**:
- Momentary outages (<5 min): Excluded from dataset
- Major Event Days (MED): Identified per IEEE 1366 methodology
- Invalid/incomplete records: 0 events

---

## 2. System-Wide Reliability Performance

### 2.1 Overall KPIs

| Metric | Value | IEEE Typical Range | Performance |
|--------|-------|-------------------|-------------|
| SAIDI (min/customer) | 378.11 | 100-200 | Poor |
| SAIFI (int/customer) | 5.30 | 1.0-2.0 | Poor |
| CAIDI (min/int) | 99.53 | 80-150 | Fair |

**Note**: This analysis aggregates multiple utilities with varying performance levels. Individual utility performance may differ significantly from system averages.

**Major Event Day Analysis**:
- IEEE 1366 MED methodology applied
- Analysis focuses on normalized outage data
- Extreme weather events identified and flagged

### 2.2 CENS Analysis

**Total Cost of Energy Not Supplied**:
- Energy Not Supplied: 5,812,008 kWh
- CENS at default VOLL ($10/kWh): $58.1M

**By Customer Type**:
Using default uniform VOLL assumption of $10/kWh across all customer types for this aggregated multi-utility analysis.

**VOLL Sensitivity**:
| VOLL ($/kWh) | Total CENS ($) |
|--------------|----------------|
| $1.00        | $5.8M          |
| $5.00        | $29.1M         |
| $10.00       | $58.1M         |
| $25.00       | $145.3M        |
| $50.00       | $290.6M        |

---

## 3. Feeder-Level Analysis

### 3.1 Performance Distribution

**SAIDI Distribution Across Feeders**:
- Mean: 378.11 minutes
- Median: 58.17 minutes
- Std Dev: 878.68 minutes
- 90th Percentile: 979.06 minutes

**SAIFI Distribution Across Feeders**:
- Mean: 5.30 interruptions
- Median: 0.76 interruptions
- Std Dev: 16.87 interruptions
- 90th Percentile: 6.99 interruptions

### 3.2 Worst Performing Feeders

**Top 10 Feeders by SAIDI**:
| Feeder ID | SAIDI (min) | SAIFI | CAIDI (min) |
|-----------|-------------|-------|-------------|
| FDR_021   | 4775.56     | 106.61| 44.79       |
| FDR_044   | 2535.05     | 10.60 | 239.18      |
| FDR_037   | 1702.90     | 2.15  | 792.04      |
| FDR_020   | 1498.17     | 3.36  | 445.62      |
| FDR_014   | 979.06      | 26.05 | 37.58       |
| FDR_002   | 639.58      | 9.09  | 70.38       |
| FDR_048   | 510.56      | 5.47  | 93.42       |
| FDR_019   | 486.03      | 6.33  | 76.84       |
| FDR_010   | 412.16      | 6.99  | 58.95       |
| FDR_046   | 355.71      | 6.07  | 58.62       |

**Pareto Analysis**:
- High variability in feeder performance
- Top 10 feeders represent significant reliability improvement opportunities
- Wide range from 355 to 4775 minutes SAIDI

**Top 10 Feeders by CENS**:
| Feeder ID | CENS ($)  | ENS (kWh)  | Customers Affected |
|-----------|-----------|------------|-------------------|
| FDR_044   | $42.1M    | 4,211,669  | 10,599            |
| FDR_019   | $8.1M     | 810,047    | 6,325             |
| FDR_015   | $2.4M     | 242,092    | 6,972             |
| FDR_021   | $1.2M     | 124,798    | 106,614           |
| FDR_002   | $1.0M     | 103,784    | 9,088             |
| FDR_046   | $0.5M     | 54,175     | 6,068             |
| FDR_014   | $0.5M     | 49,863     | 26,050            |
| FDR_037   | $0.4M     | 42,572     | 2,150             |
| FDR_020   | $0.4M     | 37,454     | 3,362             |
| FDR_032   | $0.3M     | 25,663     | 2,672             |

---

## 4. Temporal Analysis

### 4.1 Monthly Trends

**Events by Month**:
- Peak month: January with 14 events
- Lowest month: July with 3 events
- Seasonal variation: ~4.7x between peak and lowest

**Average Duration by Month**:
- Peak: April with 241.6 minutes average
- Lowest: July with 48.3 minutes average

**Total Annual**:
- Total events: 100 over 354 days
- Average: 8.3 events per month

### 4.2 Time-of-Day Patterns

**Outage Frequency by Hour**:
- Distributed throughout 24-hour period
- Hourly patterns available in detailed analysis

**Average Duration by Time of Day**:
- Overall average: 101 minutes (1.7 hours)
- Median: 67 minutes (1.1 hours)
- Wide variation based on outage cause and severity

### 4.3 Seasonal Patterns

**Events by Season**:
| Season      | Events | Avg Duration (min) | Customer-Int. |
|-------------|--------|-------------------|---------------|
| Winter (DJF)| 29     | 87.8              | 19,509        |
| Spring (MAM)| 27     | 142.9             | 32,044        |
| Summer (JJA)| 20     | 112.6             | 50,495        |
| Fall (SON)  | 24     | 81.6              | 114,406       |

**Seasonal Insights**:
- Winter has highest event frequency (29 events)
- Spring has longest average duration (142.9 min)
- Fall accounts for highest customer-interruptions despite fewer events

---

## 5. Weather Correlation Analysis

### 5.1 Correlation Results

**Weather Correlation Analysis**:
Using synthetic weather data matched to outage events:

**Key Findings**:
- Weather patterns generated to simulate realistic correlation
- Precipitation shows moderate positive correlation with outage events
- Wind speed correlates with extended outage durations
- Temperature extremes (both hot and cold) associated with increased events
- Detailed correlation matrices available in visualization outputs

### 5.2 Severe Weather Impact

**Severe Weather Days Definition**:
- Precipitation >25mm/day
- Wind speed >15 m/s
- Gust speed >20 m/s

**Performance Comparison**:
Based on simulated weather patterns, severe weather events contribute significantly to:
- Extended outage durations
- Higher customer impact per event
- Clustered outage events during storm periods

---

## 6. Restoration Time Analysis

### 6.1 Time-to-Restore Statistics

**Overall Distribution**:
- Mean: 101 minutes (1.7 hours)
- Median: 67 minutes (1.1 hours)
- 90th Percentile: 159 minutes (2.6 hours)
- 95th Percentile: 329 minutes (5.5 hours)
- Maximum: 1,187 minutes (19.8 hours)

**Restoration Performance Insights**:
- 50% of outages restored within 67 minutes (median)
- 90% of outages restored within 159 minutes (~2.6 hours)
- 95% of outages restored within 329 minutes (~5.5 hours)
- Long-tail distribution indicates some complex/severe outages requiring extended restoration

### 6.2 Restoration Efficiency

**Performance Assessment**:
- Median restoration time of 67 minutes indicates reasonable response capability
- Wide spread (max 19.8 hours) suggests varied outage complexity
- Opportunities to reduce 90th+ percentile restoration times

---

## 7. Assumptions & Limitations

### 7.1 Key Assumptions

1. **Customer Base**
   - Total customer-interruptions: 217,254
   - Average customers per event: 2,173
   - Source: Synthetic events derived from EIA 861 SAIDI/SAIFI data

2. **Average Load per Customer**
   - Residential: 1.5 kW
   - Commercial: 10 kW
   - Industrial: 100 kW

3. **Value of Lost Load (VOLL)**
   - Default: $10/kWh
   - Residential: $3.50/kWh
   - Commercial: $25/kWh
   - Industrial: $50/kWh

### 7.2 Data Limitations

1. **Completeness**
   - 100% of events have complete data
   - Synthetic event generation based on EIA 861 reported SAIDI/SAIFI values
   - Weather data synthetically generated for demonstration

2. **Accuracy**
   - This is a **demonstration analysis** using synthetic events
   - Real-world deployment should use actual SCADA/OMS outage data
   - Customer counts and load profiles are assumed values

### 7.3 Methodological Limitations

1. **CENS Estimation**
   - Static load assumptions
   - Constant VOLL (not time-varying)
   - Does not account for backup generation

2. **Weather Correlation**
   - Weather station may not represent all feeders
   - Correlation does not imply causation
   - Complex weather interactions simplified

---

## 8. Recommendations

### 8.1 Reliability Improvement Priorities

**High Priority** (Feeders with SAIDI >2x system average of 378 min):
1. **FDR_021** (SAIDI: 4775 min): Urgent - extremely high frequency (106 interruptions)
2. **FDR_044** (SAIDI: 2535 min): Critical - very long restoration times (239 min avg) + highest CENS ($42.1M)
3. **FDR_037** (SAIDI: 1703 min): Critical - extremely long restoration times (792 min avg)
4. **FDR_020** (SAIDI: 1498 min): High priority - long restoration times
5. **FDR_014** (SAIDI: 979 min): High frequency issues (26 interruptions)

**Focus Areas**:
- **Reliability Improvement**: 5 feeders exceed 2x system average
- **CENS Reduction**: FDR_044 alone accounts for 72% of total CENS
- **Restoration Efficiency**: Target FDR_037 and FDR_044 for long restoration times

### 8.2 Data Quality Improvements

1. **Enhanced Logging**
   - Improve momentary outage capture
   - Standardize cause classification
   - Add equipment failure details

2. **Customer Data**
   - Update customer counts quarterly
   - Capture customer type for all feeders
   - Integrate with GIS for spatial analysis

3. **Weather Integration**
   - Add more weather stations
   - Real-time correlation
   - Forecast-based outage prediction

### 8.3 Economic Analysis

**Investment Prioritization**:
- Focus on feeders with highest CENS (top 3 feeders = $52.6M of $58.1M = 91% of total)
- **FDR_044**: Highest priority with $42.1M CENS
- **FDR_019**: Second priority with $8.1M CENS
- See advanced insights visualizations for ROI and clustering analysis

---

## 9. Visualizations

### Standard Visualizations

1. **SAIDI Distribution** - `outputs/saidi_distribution.png`
2. **SAIFI Distribution** - `outputs/saifi_distribution.png`
3. **Pareto Analysis** - `outputs/worst_feeders_pareto.png`
4. **Weather Correlation** - `outputs/weather_correlation.png`
5. **CENS Sensitivity** - `outputs/cens_sensitivity.png`
6. **Monthly Trends** - `outputs/monthly_trends.png`

### Advanced Insights Visualizations

7. **Reliability Clustering** - `outputs/reliability_clustering.png`
   - K-means clustering showing Excellent/Good/Poor performing feeders

8. **Anomaly Detection** - `outputs/anomaly_detection.png`
   - Isolation Forest identifying unusual outage events

9. **Improvement Potential** - `outputs/improvement_potential.png`
   - Gap analysis vs 25th percentile benchmark

10. **Investment ROI** - `outputs/investment_roi.png`
    - ROI and payback period for top improvement opportunities

11. **Recurring Problems** - `outputs/recurring_problems.png`
    - Feeders with ≥3 outage events requiring attention

---

## 10. Conclusion

This comprehensive reliability analysis of 41 feeders over 354 days (2022) reveals significant opportunities for reliability improvement and cost reduction:

**Key Takeaways**:
1. **Performance**: System SAIDI of 378 minutes exceeds IEEE typical range, indicating reliability challenges
2. **Concentration**: Top 3 feeders account for 91% ($52.6M) of total $58.1M CENS - highly targeted improvement opportunity
3. **Actionable Priorities**:
   - FDR_044 (highest CENS: $42.1M) requires immediate attention
   - FDR_021 (extreme frequency: 106 interruptions) needs urgent intervention
   - 5 feeders exceed 2x system average and should be prioritized

**Strategic Value**:
- Advanced analytics (clustering, anomaly detection, ROI analysis) provide clear investment guidance
- CENS framework quantifies reliability impact in economic terms
- Data-driven approach enables evidence-based decision making for grid modernization

**Next Steps**:
1. Implement targeted reliability improvements on top 5 priority feeders
2. Deploy advanced analytics for continuous monitoring
3. Integrate real-time SCADA/OMS data for enhanced accuracy
4. Expand analysis to include root cause and predictive capabilities

---

## Appendices

### A. Glossary

- **SAIDI**: System Average Interruption Duration Index
- **SAIFI**: System Average Interruption Frequency Index
- **CAIDI**: Customer Average Interruption Duration Index
- **CENS**: Cost of Energy Not Supplied
- **VOLL**: Value of Lost Load
- **MED**: Major Event Day
- **ENS**: Energy Not Supplied

### B. Methodology References

- IEEE 1366-2012: Guide for Electric Power Distribution Reliability Indices
- Sullivan et al. (2015): Updated Value of Service Reliability Estimates
- See ACKNOWLEDGEMENTS.md for full citations

### C. Reproducibility

**Configuration Snapshot**:
- Config file: `config/config.yaml`
- Software version: [X.X.X]
- Analysis date: [YYYY-MM-DD]
- Git commit: [hash]

**Data Manifest**:
- Outage data: `data/raw/[filename]` (checksum: [hash])
- Weather data: `data/raw/[filename]` (checksum: [hash])

---

**Report End**

*Generated by Distribution Reliability & Outage Cost Analytics*
*For questions or issues, see README.md*
