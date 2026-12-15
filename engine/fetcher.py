
import requests
import pandas as pd
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

session = requests.Session()

retry_strategy = Retry(
    total=3,
    connect=3,
    read=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("https://", adapter)

def fetch_agro_telemetry(lat: float, lon: float) -> pd.DataFrame:

    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation_probability",
            "precipitation",
            "wind_speed_10m",
            "et0_fao_evapotranspiration",
            "soil_moisture_3_to_9cm"
        ],
        "timezone": "auto",
        "forecast_days": 7
    }

    try:
        response = session.get(
            OPEN_METEO_URL,
            params=params,
            timeout=(10, 30)
        )
        response.raise_for_status()

        data = response.json()
        df = pd.DataFrame(data.get("hourly", {}))

        if df.empty or "time" not in df.columns:
            raise ValueError("Open-Meteo returned no hourly data")

        df["time"] = pd.to_datetime(df["time"])
        df.set_index("time", inplace=True)

        return df

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Weather API request failed: {error}"
        ) from error
        
