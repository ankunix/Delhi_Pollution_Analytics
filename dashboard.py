import streamlit as st
import pandas as pd
import numpy as np
from ai_utils import get_ai_engine
from aqi_utils import calculate_aqi

st.title("Delhi Air Pollution Analysis")

st.markdown("""
This dashboard analyzes the historical daily ambient air quality data in Delhi from 2005 to 2015.
The data is sourced from the Government of India's open data portal: [data.gov.in](https://data.gov.in/catalog/historical-daily-ambient-air-quality-data).

**Note:** The data for the year 2010 is not available.
""")

@st.cache_data
def load_data():
    data = pd.read_csv('delhi_data.csv')
    # Clean column names
    data.columns = data.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('/', '_').str.replace('.', '')
    # Rename pm_2.5 to pm2_5
    if 'pm_25' in data.columns:
        data = data.rename(columns={'pm_25': 'pm2_5'})

    # Convert date
    data['sampling_date'] = pd.to_datetime(data['sampling_date'], format='%d-%m-%y', errors='coerce')

    # Convert pollutant columns to numeric
    pollutant_cols = ['no2', 'so2', 'rspm_pm10', 'spm', 'pm2_5']
    for col in pollutant_cols:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors='coerce')

    # Add year column
    data['year'] = data['sampling_date'].dt.year

    return data

data = load_data()

st.sidebar.title("Filters")

# Year filter
years = sorted(data['year'].unique())
selected_years = st.sidebar.multiselect("Select Year(s)", years, default=years)

# Location filter
locations = sorted(data['location_of_monitoring_station'].unique())
selected_locations = st.sidebar.multiselect("Select Location(s)", locations, default=locations)

# Pollutant filter
pollutants = ['no2', 'so2', 'rspm_pm10', 'spm', 'pm2_5']
selected_pollutant = st.sidebar.selectbox("Select Pollutant", pollutants)

# --- AI Chatbot ---
st.sidebar.title("AI Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.sidebar.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.sidebar.chat_input("Ask a question about the data..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.sidebar.chat_message("user"):
        st.markdown(prompt)

    with st.sidebar.chat_message("assistant"):
        with st.spinner("Thinking..."):
            if ai_engine:
                history = [{"user": m["content"], "bot": ""} for m in st.session_state.messages if m["role"] == "user"]
                response = ai_engine.chat(prompt, history)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            else:
                st.markdown("AI engine not available.")
                st.session_state.messages.append({"role": "assistant", "content": "AI engine not available."})


# Filter data
filtered_data = data[
    (data['year'].isin(selected_years)) &
    (data['location_of_monitoring_station'].isin(selected_locations))
]

# --- Main View ---
st.title("Delhi Air Pollution Dashboard")

# Key Metrics
st.header("Key Metrics")
col1, col2, col3, col4 = st.columns(4)

avg_pollutant = filtered_data[selected_pollutant].mean()
avg_no2 = filtered_data['no2'].mean()
avg_so2 = filtered_data['so2'].mean()
aqi, aqi_category = calculate_aqi(filtered_data)

col1.metric(f"Average {selected_pollutant.upper()}", f"{avg_pollutant:.2f} µg/m³")
col2.metric("Average NO2", f"{avg_no2:.2f} µg/m³")
col3.metric("Average SO2", f"{avg_so2:.2f} µg/m³")
if aqi:
    col4.metric("Overall AQI", f"{aqi:.2f} ({aqi_category})")
else:
    col4.metric("Overall AQI", "Not available")

# Time Series Chart
st.header(f"{selected_pollutant.upper()} Levels Over Time")
# Resample data to get monthly averages
time_series_data = filtered_data.set_index('sampling_date')
monthly_avg = time_series_data[selected_pollutant].resample('M').mean()
st.line_chart(monthly_avg)

# Health Impacts
with st.expander("Health Impacts of Air Pollution"):
    st.markdown("""
    Air pollution can have a significant impact on human health. The following are some of the health effects associated with the pollutants in this dataset:

    **Particulate Matter (PM2.5 and PM10):**
    - **Source:** Combustion of gasoline, oil, diesel fuel, or wood; dust from construction sites, landfills, and agriculture; wildfires; industrial sources.
    - **Health Effects:** Premature death in people with heart or lung disease, nonfatal heart attacks, irregular heartbeat, aggravated asthma, decreased lung function, and increased respiratory symptoms, such as irritation of the airways, coughing, or difficulty breathing. Small particles (PM2.5) are particularly dangerous as they can get deep into the lungs and even enter the bloodstream.

    **Nitrogen Dioxide (NO2):**
    - **Source:** Burning of fuel, such as from cars, trucks, buses, power plants, and off-road equipment.
    - **Health Effects:** Can aggravate respiratory diseases, particularly asthma, leading to respiratory symptoms (such as coughing, wheezing or difficulty breathing). Longer exposures can contribute to the development of asthma and potentially increase susceptibility to respiratory infections.

    **Sulphur Dioxide (SO2):**
    - **Source:** Burning of fossil fuels by power plants and other industrial facilities.
    - **Health Effects:** Can affect the respiratory system and the functions of the lungs, and causes irritation of the eyes. SO2 is also associated with asthma and chronic bronchitis and can make people more susceptible to respiratory tract infections.

    *Information sourced from the US EPA and California Air Resources Board.*
    """)

ai_engine = get_ai_engine()

# AI-Powered Summary
if ai_engine:
    st.header("AI-Powered Summary")
    if st.button("Generate AI Summary"):
        with st.spinner("Generating summary..."):
            summary = ai_engine.generate_summary(filtered_data)
            st.markdown(summary)
