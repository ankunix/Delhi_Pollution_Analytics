import pandas as pd

def get_aqi_bucket(aqi):
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Satisfactory"
    elif aqi <= 200:
        return "Moderate"
    elif aqi <= 300:
        return "Poor"
    elif aqi <= 400:
        return "Very Poor"
    else:
        return "Severe"

def calculate_aqi(df):
    # Pollutant breakpoints and AQI ranges for India
    aqi_data = {
        'pm2_5': [
            (0, 30, 0, 50),
            (31, 60, 51, 100),
            (61, 90, 101, 200),
            (91, 120, 201, 300),
            (121, 250, 301, 400),
            (251, float('inf'), 401, 500)
        ],
        'rspm_pm10': [
            (0, 50, 0, 50),
            (51, 100, 51, 100),
            (101, 250, 101, 200),
            (251, 350, 201, 300),
            (351, 430, 301, 400),
            (431, float('inf'), 401, 500)
        ],
        'no2': [
            (0, 40, 0, 50),
            (41, 80, 51, 100),
            (81, 180, 101, 200),
            (181, 280, 201, 300),
            (281, 400, 301, 400),
            (401, float('inf'), 401, 500)
        ],
        'so2': [
            (0, 40, 0, 50),
            (41, 80, 51, 100),
            (81, 380, 101, 200),
            (381, 800, 201, 300),
            (801, 1600, 301, 400),
            (1601, float('inf'), 401, 500)
        ]
    }

    def calculate_sub_index(value, pollutant):
        if pd.isna(value):
            return None
        ranges = aqi_data.get(pollutant)
        if not ranges:
            return None

        for r in ranges:
            bp_lo, bp_hi, i_lo, i_hi = r
            if bp_lo <= value <= bp_hi:
                return ((i_hi - i_lo) / (bp_hi - bp_lo)) * (value - bp_lo) + i_lo
        return None

    sub_indices = []
    for pollutant in aqi_data.keys():
        if pollutant in df.columns:
            # Calculate the average concentration for the period
            avg_concentration = df[pollutant].mean()
            sub_index = calculate_sub_index(avg_concentration, pollutant)
            if sub_index is not None:
                sub_indices.append(sub_index)

    if not sub_indices:
        return None, "Not enough data to calculate AQI"

    final_aqi = max(sub_indices)
    aqi_category = get_aqi_bucket(final_aqi)

    return final_aqi, aqi_category
