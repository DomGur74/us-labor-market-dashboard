# U.S. Labor Market Insight Dashboard

An interactive dashboard for exploring key U.S. labor market and economic indicators using data from the U.S. Bureau of Labor Statistics (BLS).

**Live dashboard:** https://doms-us-labor-market-dashboard.streamlit.app/  
**GitHub repository:** https://github.com/DomGur74/us-labor-market-dashboard

**Youtube Link:** https://youtu.be/MCVB7N0xZ7A

## Project Overview

The dashboard brings together seven indicators to help users examine employment, unemployment, wages, working hours, consumer prices, and labor productivity. Historical observations are stored in a repository-hosted CSV file and displayed through interactive Plotly charts in Streamlit.

The project uses the BLS Public Data API to retrieve observations. A GitHub Actions workflow is scheduled to run once per month, retrieve recent data, merge it with the existing dataset, and commit changes when the dataset has been updated. The dashboard reads the stored CSV file; it does not make a new BLS API request whenever the app loads.

## Indicators

The dashboard tracks seven key U.S. labor market and economic indicators from the Bureau of Labor Statistics (BLS).

1. **Civilian Employment**
   - BLS Series ID: `LNS12000000`
   - Frequency: Monthly

2. **Total Nonfarm Employment**
   - BLS Series ID: `CES0000000001`
   - Frequency: Monthly

3. **Unemployment Rate**
   - BLS Series ID: `LNS14000000`
   - Frequency: Monthly

4. **Average Hourly Earnings**
   - BLS Series ID: `CES0500000003`
   - Frequency: Monthly

5. **Average Weekly Hours**
   - BLS Series ID: `CES0500000002`
   - Frequency: Monthly

6. **Consumer Price Index (CPI)**
   - BLS Series ID: `CUUR0000SA0`
   - Frequency: Monthly

7. **Labor Productivity**
   - BLS Series ID: `PRS85006092`
   - Frequency: Quarterly
     
The indicators have different units and reporting frequencies. Labor productivity is quarterly, while the other six indicators are monthly. The dashboard calculates year-over-year CPI inflation for its summary display; the CPI chart itself shows the index.

## Data and Update Process

The historical dataset is stored at `data/labor_market_data.csv`. The data collection and update code is in `scripts/update_data.py`.

The GitHub Actions workflow is located at `.github/workflows/update-data.yml`. It runs on a monthly schedule (the 20th of each month at 8 am central) and can also be started manually from the repository's Actions tab. 

During an update, the script:
1. Requests recent observations for the seven selected BLS series.
2. Converts monthly and quarterly observations into dates and a consistent tabular structure.
3. Combines the new observations with the existing historical dataset.
4. Removes duplicate date-and-series combinations, keeping the newest returned observation so that BLS revisions can be incorporated.
5. Checks that the expected indicators are present and that dates and values are valid.
6. Saves the updated CSV file. GitHub Actions commits and pushes the file only when it has changed.

This scheduled workflow keeps data collection separate from dashboard use. Opening the Streamlit dashboard does not trigger a new data collection request.

## Parts of the Project

app.py – Main Streamlit dashboard application.

data/labor_market_data.csv – Historical dataset used by the dashboard.

scripts/update_data.py – Retrieves, processes, and updates BLS observations.

.github/workflows/update-data.yml – Automates monthly dataset updates through GitHub Actions.

requirements.txt – Lists the Python packages required to run the project.

README.md – Provides project information and setup instructions.

## Data Sources and References

- U.S. Bureau of Labor Statistics, [Public Data API](https://www.bls.gov/developers/): source of the labor market and price observations used in this project.
- U.S. Bureau of Labor Statistics, [BLS Data Tools](https://www.bls.gov/data/): access to the underlying time series and series information.
- [Streamlit documentation](https://docs.streamlit.io/): framework used to build and deploy the dashboard.
- [Plotly documentation](https://plotly.com/python/): interactive charts used in the dashboard.
- Stackoverflow (https://stackoverflow.com/): resource used to determine code used and how to implement it 

## AI Assistance Disclosure

ChatGPT was used as a supplemental learning and development resource throughout this project. It assisted with understanding Python concepts, troubleshooting errors, reviewing code, and discussing implementation approaches for the data collection process and Streamlit dashboard. I made the final decisions regarding project scope, indicator selection, data processing, dashboard design, and implementation. I also reviewed and tested the code and completed the project with the assistance of these tools.

