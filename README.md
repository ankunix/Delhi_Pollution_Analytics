# Delhi Pollution Analytics Dashboard
[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/ankunix/Delhi_Pollution_Analytics/master)

This project provides an interactive dashboard to analyze the historical daily ambient air quality data in Delhi from 2005 to 2015. The dashboard is built with Streamlit and includes AI-powered features to make the data more accessible and insightful.

## Features
- **Interactive Dashboard:** Filter data by year and monitoring station.
- **Key Metrics:** View key pollution metrics, including an overall Air Quality Index (AQI) calculated based on Indian standards.
- **Time Series Analysis:** Visualize pollution trends over time with interactive charts.
- **AI-Powered Summary:** Generate a textual summary of the selected data with the click of a button.
- **AI Chatbot:** Ask questions about the data in natural language.
- **Health Impacts Information:** Learn about the health impacts of different pollutants.

## Data
The raw data is available in the `delhi_data/` directory as JSON files, with each file corresponding to a year. Note that data for the year 2010 is missing. The data is sourced from the Government of India's open data portal: [data.gov.in](https://data.gov.in/catalog/historical-daily-ambient-air-quality-data).

The combined and cleaned dataset is available as `delhi_data.csv`.

## How to Run

### 1. Old Notebooks
The original Jupyter notebooks for data ingestion and analysis are still available:
- `Data Ingestion.ipynb`: Ingests, cleans, and combines the raw JSON data.
- `Statistical Analysis.ipynb`: A starting point for statistical analysis (under development).

To run the notebooks, you need Python and the following libraries:
```bash
pip install pandas numpy jupyter
jupyter notebook
```

### 2. Interactive Dashboard
To run the interactive dashboard, you need to have Python and the following libraries installed:
- streamlit
- pandas
- numpy

You can install them using pip:
```bash
pip install streamlit pandas numpy
```

Then, run the Streamlit app:
```bash
streamlit run dashboard.py
```

## Configuration for AI Features
The AI-powered summary and chatbot features use the Hugging Face Inference API. To use these features, you need a Hugging Face API token.

1.  **Get a Hugging Face API token:**
    - Go to the [Hugging Face website](https://huggingface.co/) and create an account if you don't have one.
    - Go to your profile settings and then to the "Access Tokens" section.
    - Create a new token with "read" permissions.

2.  **Set up Streamlit secrets:**
    - Create a file named `secrets.toml` in a `.streamlit` directory in your project's root folder.
    - Add your Hugging Face API token to the `secrets.toml` file like this:
      ```toml
      HUGGINGFACE_API_TOKEN = "your-token-goes-here"
      ```

## Limitations
- **External API:** The AI features rely on the Hugging Face Inference API, which might have rate limits or be unavailable at times.
- **Static Dataset:** The dashboard currently uses a static dataset from 2005-2015. A future enhancement would be to connect it to a live data API.
