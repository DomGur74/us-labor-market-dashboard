# U.S. Labor Market Monitor

An interactive dashboard for exploring key U.S. labor market and economic indicators using data from the U.S. Bureau of Labor Statistics (BLS).

**Live dashboard:** https://doms-us-labor-market-dashboard.streamlit.app/  
**GitHub repository:** https://github.com/DomGur74/us-labor-market-dashboard

## Project Overview

The dashboard brings together seven indicators to help users examine employment, unemployment, wages, working hours, consumer prices, and labor productivity. Historical observations are stored in a repository-hosted CSV file and displayed through interactive Plotly charts in Streamlit.

The project uses the BLS Public Data API to retrieve observations. A GitHub Actions workflow is scheduled to run once per month, retrieve recent data, merge it with the existing dataset, and commit changes when the dataset has been updated. The dashboard reads the stored CSV file; it does not make a new BLS API request whenever the app loads.

## Indicators

| Indicator | BLS series ID | Frequency | What it measures |
|---|---|---|---|
| Civilian Employment | `LNS12000000` | Monthly | Number of employed people in the civilian labor force. |
| Total Nonfarm Employment | `CES0000000001` | Monthly | Number of employees on nonfarm payrolls. |
| Unemployment Rate | `LNS14000000` | Monthly | Unemployed people as a percentage of the civilian labor force. |
| Average Hourly Earnings | `CES0500000003` | Monthly | Average hourly earnings of employees. |
| Average Weekly Hours | `CES0500000002` | Monthly | Average weekly hours worked by employees. |
| Labor Productivity | `PRS85006092` | Quarterly | Nonfarm business labor productivity growth. |
| Consumer Price Index (CPI) | `CUUR0000SA0` | Monthly | Consumer price index for all urban consumers, U.S. city average, all items. |

The indicators have different units and reporting frequencies. In particular, labor productivity is quarterly, while the other six indicators are monthly. The dashboard calculates year-over-year CPI inflation for its summary display; the CPI chart itself shows the index.

## Data and Update Process

The historical dataset is stored at `data/labor_market_data.csv`. The data collection and update code is in `scripts/update_data.py`.

The GitHub Actions workflow is located at `.github/workflows/update-data.yml`. It runs on a monthly schedule (the 20th of each month at 14:00 UTC) and can also be started manually from the repository's Actions tab. During an update, the script:

1. Requests recent observations for the seven selected BLS series.
2. Converts monthly and quarterly observations into dates and a consistent tabular structure.
3. Combines the new observations with the existing historical dataset.
4. Removes duplicate date-and-series combinations, keeping the newest returned observation so that BLS revisions can be incorporated.
5. Checks that the expected indicators are present and that dates and values are valid.
6. Saves the updated CSV file. GitHub Actions commits and pushes the file only when it has changed.

This scheduled workflow keeps data collection separate from dashboard use. Opening the Streamlit dashboard does not trigger a new data collection request.

## Run the Dashboard Locally

Python 3.11 is recommended.

1. Clone this repository.
2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the Streamlit app:
   ```bash
   streamlit run app.py
   ```

The dashboard loads the existing dataset from `data/labor_market_data.csv`. To update the dataset, run the update script from the repository root:

```bash
python scripts/update_data.py
```

## Data Sources and References

- U.S. Bureau of Labor Statistics, [Public Data API](https://www.bls.gov/developers/): source of the labor market and price observations used in this project.
- U.S. Bureau of Labor Statistics, [BLS Data Tools](https://www.bls.gov/data/): access to the underlying time series and series information.
- [Streamlit documentation](https://docs.streamlit.io/): framework used to build and deploy the dashboard.
- [Plotly documentation](https://plotly.com/python/): interactive charts used in the dashboard.

## AI Assistance Disclosure

ChatGPT was used as a supplemental development tool to help explain code, troubleshoot errors, review implementation choices, and refine portions of the data-processing scripts and Streamlit dashboard. I reviewed and tested the project code and made the final decisions about the indicators, project requirements, data presentation, and implementation. The project was developed and completed through my own work with AI assistance.

