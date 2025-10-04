# Research Notes & Methodology

This document details the methodology, assumptions, and analytical decisions made in this project.

## Table of Contents
1. [KPI Definitions](#kpi-definitions)
2. [Data Standardization](#data-standardization)
3. [Assumptions](#assumptions)
4. [Devil's Advocate Checks](#devils-advocate-checks)
5. [Sensitivity Analyses](#sensitivity-analyses)
6. [References](#references)

---

## KPI Definitions

### IEEE 1366 Reliability Indices

#### SAIDI (System Average Interruption Duration Index)
**Definition**: Average interruption duration per customer served.

```
SAIDI = Σ(Customer Interruption Durations) / Total Customers Served
```

**Units**: Minutes per customer (or hours per customer)

**Interpretation**:
- Lower is better
- Typical U.S. utility: 100-200 minutes/year
- Includes sustained outages only (>5 minutes by default)

**Implementation Notes**:
- Exclude momentary interruptions (<5 min)
- Major Event Days can be excluded per IEEE 1366
- Calculate per feeder, substation, or system-wide

#### SAIFI (System Average Interruption Frequency Index)
**Definition**: Average number of interruptions per customer served.

```
SAIFI = Σ(Customer Interruptions) / Total Customers Served
```

**Units**: Interruptions per customer (dimensionless)

**Interpretation**:
- Lower is better
- Typical U.S. utility: 1-2 interruptions/year
- Measures frequency, not duration

**Implementation Notes**:
- Count each customer affected in each event
- Exclude momentary interruptions
- Multi-hour outages count as single interruption

#### CAIDI (Customer Average Interruption Duration Index)
**Definition**: Average duration of interruptions experienced.

```
CAIDI = SAIDI / SAIFI = Average Outage Duration per Interruption
```

**Units**: Minutes per interruption

**Interpretation**:
- Indicates restoration efficiency
- Lower values suggest faster restoration
- Independent of frequency

### Momentary vs. Sustained Outages

**IEEE 1366 Definitions**:
- **Momentary**: Outage duration < 5 minutes
- **Sustained**: Outage duration ≥ 5 minutes

**Configuration**: Threshold configurable in `config/config.yaml` (default: 5 minutes)

**Rationale**: Momentary outages often result from automatic reclosing; excluding them focuses on customer-impacting events.

### Major Event Day (MED) Exclusion

**IEEE 1366 Method**:
```
TMED = α + β × σ
```
Where:
- α = mean daily SAIDI (log-normal distribution)
- β = 2.5 (IEEE recommendation)
- σ = standard deviation of daily SAIDI

**Implementation**:
1. Calculate daily SAIDI for all days
2. Compute mean (α) and std dev (σ)
3. Set threshold TMED = α + 2.5σ
4. Exclude days with SAIDI > TMED
5. Recalculate KPIs without major event days

**Rationale**: Extreme weather events distort normal reliability performance; MED exclusion allows comparison of baseline performance.

---

## Data Standardization

### Schema Requirements

**Minimum Required Fields**:
- `event_id`: Unique identifier
- `start_time`: Event start timestamp (UTC)
- `end_time`: Event end timestamp (UTC)
- `customers_affected`: Integer count

**Optional Fields**:
- `feeder_id`: Feeder identifier
- `substation_id`: Substation identifier
- `location_id`: General location
- `outage_cause`: Cause classification
- `customer_type`: Residential/commercial/industrial
- `weather_related`: Boolean flag

### Timezone Handling

**Standard**: All timestamps converted to UTC during standardization.

**Rationale**:
- Avoids DST ambiguity
- Facilitates multi-region analysis
- Weather data typically in UTC

**Implementation**: Configure source timezone in `config.yaml`, conversion automatic.

### Duration Calculation

```python
duration_minutes = (end_time - start_time).total_seconds() / 60
```

**Edge Cases**:
- Negative duration: Set to 0, log warning (data quality issue)
- Very long durations (>7 days): Flag for review (may indicate data error)
- Exactly 0 duration: Classify as momentary

### Deduplication

**Strategy**: Drop duplicates based on `event_id`

**Handling**:
- Keep first occurrence by default
- Log count of duplicates removed
- If >5% duplicates, investigate data source

**Overlapping Events**:
- Do NOT merge overlapping events on same feeder
- Each reported event counted separately
- May lead to slight over-counting if utility reports overlap

---

## Assumptions

### Customer Base Assumptions

**Default**: 10,000 customers (configurable)

**Per-Feeder Estimation**:
1. If customer count data available: Use actual
2. If total customers known: Divide equally by number of feeders
3. If unknown: Use regional typical values (500-2000 customers/feeder)

**Impact on KPIs**:
- SAIDI/SAIFI scale inversely with customer base
- If customer base overstated → KPIs underestimated
- Critical to use accurate customer counts for benchmarking

### Average Load per Customer

**Values** (configurable in `config.yaml`):
- Residential: 1.5 kW
- Commercial: 10 kW
- Industrial: 100 kW

**Source**: EIA Electric Power Annual, typical U.S. averages

**Notes**:
- Assumes average load during outage (conservative)
- Does NOT account for time-of-day variation
- Does NOT account for diversity factor

**Alternative**: Use actual metered load if available

### Value of Lost Load (VOLL)

**Default Values**:
- Mixed customer base: $10/kWh
- Residential: $3.50/kWh
- Commercial: $25/kWh
- Industrial: $50/kWh

**Sources**:
- Sullivan et al. (2015) - LBNL study
- London Economics (2013) - UK VOLL study
- Adjustments for U.S. dollar inflation

**Considerations**:
- VOLL varies by:
  - Customer type
  - Outage duration
  - Time of day/year
  - Prior notification
- Single-value VOLL is simplification
- Sensitivity analysis addresses uncertainty

### Weather Correlation Assumptions

**Severe Weather Thresholds** (configurable):
- Precipitation: >25mm/day
- Wind speed: >15 m/s
- Gust speed: >20 m/s

**Correlation Lags**:
- Test 0, 1, 2 day lags
- Accounts for delayed impacts
- Example: Ice storm → tree failures next day

**Spatial Matching**:
- Weather station matched to utility service area
- Assumes weather is uniform across area (not always true)
- Large service areas may need multiple stations

---

## Devil's Advocate Checks

### 1. Under-Reporting Bias

**Question**: Are small outages missing from data?

**Analysis**:
- Plot distribution of event durations
- Check for suspicious gaps (e.g., no events 5-10 minutes)
- Compare momentary vs. sustained ratio to IEEE benchmarks

**Findings**:
- If momentary events <10% of total → likely underreported
- Utilities may not log brief interruptions
- Impact: SAIFI understated

**Mitigation**: Document limitation; focus on sustained outages

### 2. Inconsistent Customer Counts

**Question**: Do customer counts change over time?

**Analysis**:
- Track customer base monthly/quarterly
- Check for sudden jumps (data errors or mergers)
- Verify against utility service territory changes

**Impact**:
- Trend analysis may show false improvements/degradations
- KPI comparisons across periods invalid if customers change

**Mitigation**: Normalize KPIs to customer count at calculation time

### 3. Storm Clusters (Non-Independence)

**Question**: Are outages during storms independent events?

**Issue**: Multiple outages during one storm may not be "independent"

**Analysis**:
- Cluster events by time windows (e.g., same day)
- Compare storm-day vs. normal-day KPIs
- Use Major Event Day exclusion

**Impact**:
- Without MED exclusion, single storm dominates annual KPIs
- Year-to-year variation driven by extreme events

**Mitigation**: Report KPIs both with/without major events

### 4. Outage Cause Attribution

**Question**: Is cause classification consistent?

**Analysis**:
- Check for "unknown" cause prevalence
- Compare cause distributions across feeders/years
- Validate weather-related flag vs. actual weather

**Findings**:
- Utilities may inconsistently classify causes
- "Unknown" may be catch-all for miscellaneous
- Weather attribution may be subjective

**Mitigation**: Focus on total reliability; cause as secondary analysis

### 5. Restoration Time Accuracy

**Question**: Are end_times accurately recorded?

**Issue**:
- Restoration may be gradual (phased)
- Logging delays
- Automated systems vs. manual entry

**Analysis**:
- Check for rounded times (e.g., all end at :00)
- Compare to service call logs if available
- Look for impossibly fast restorations (<1 minute for large outage)

**Impact**: Duration and CAIDI may be biased

**Mitigation**: Document data quality; use median instead of mean where appropriate

---

## Sensitivity Analyses

### VOLL Sensitivity

**Range Tested**: $1, $5, $10, $25, $50, $100 per kWh

**Purpose**: CENS is highly sensitive to VOLL assumption

**Findings**:
- CENS scales linearly with VOLL
- Order-of-magnitude range captures uncertainty
- Policy makers should consider range, not point estimate

**Recommendation**: Report CENS for multiple VOLL scenarios

### Momentary Threshold Sensitivity

**Range Tested**: 1, 3, 5, 10 minutes

**Purpose**: Understand impact of threshold definition

**Expected**:
- Lower threshold → more events excluded → lower SAIDI/SAIFI
- IEEE standard is 5 min, but varies by utility

**Use Case**: Compare to utilities with different reporting standards

### Customer Base Sensitivity

**Approach**: Vary customer base ±20%

**Purpose**: Assess impact of customer count uncertainty

**Impact**:
- SAIDI/SAIFI inversely proportional to customer base
- 20% error in customers → 20% error in KPIs

**Recommendation**: Invest in accurate customer count data

### Average Load Sensitivity

**Approach**: Vary avg load per customer type by ±30%

**Purpose**: CENS depends on load assumption

**Impact**:
- CENS scales linearly with assumed load
- Less critical than VOLL uncertainty

---

## Limitations

### Data Limitations

1. **Incomplete Historical Data**
   - Some utilities lack detailed event logs
   - Weather data may have gaps
   - Customer demographics may be aggregated

2. **Reporting Inconsistencies**
   - Different utilities use different thresholds
   - Cause classifications not standardized
   - Automated vs. manual reporting differences

3. **Spatial Resolution**
   - Feeder-level data ideal; not always available
   - Weather station coverage may be sparse
   - Service territory boundaries may be approximate

### Methodological Limitations

1. **Static Load Assumption**
   - Does not account for time-of-day load variation
   - Seasonal demand differences ignored
   - Industrial load highly variable

2. **VOLL Simplification**
   - Single VOLL per customer type
   - Does not vary by duration, time, or notification
   - Regional economic differences not captured

3. **Weather Correlation**
   - Correlation ≠ causation
   - Spatial mismatch between weather and outages
   - Complex interactions (temperature + precipitation)

4. **Aggregation Effects**
   - System-wide KPIs obscure feeder-level issues
   - Temporal aggregation (monthly/annual) smooths peaks
   - Customer type aggregation loses granularity

---

## Future Enhancements

### Data Integration
- [ ] Real-time outage data (if available)
- [ ] Asset data (equipment age, type)
- [ ] Vegetation management records
- [ ] Customer complaint data

### Advanced Analytics
- [ ] Predictive modeling (outage risk)
- [ ] Machine learning for cause classification
- [ ] Bayesian uncertainty quantification
- [ ] Spatial analysis (GIS integration)

### Methodology Refinements
- [ ] Time-varying VOLL curves
- [ ] Load profile integration (smart meter data)
- [ ] Probabilistic CENS estimation
- [ ] Multi-criteria decision analysis

---

## References

See [ACKNOWLEDGEMENTS.md](../ACKNOWLEDGEMENTS.md) for full citations.

**Key Standards**:
- IEEE 1366-2012
- IEC 61000-4-30 (power quality)

**Key Papers**:
- Sullivan et al. (2015) - VOLL study
- Billinton & Allan (1996) - Reliability evaluation

**Regulatory Guidance**:
- CEER benchmarking reports
- State PUC reliability standards

---

## Change Log

| Date       | Author | Change Description |
|------------|--------|--------------------|
| 2025-10-04 | Initial | Created methodology documentation |

---

**Note**: This is a living document. Update as methodology evolves or new data sources are integrated.
