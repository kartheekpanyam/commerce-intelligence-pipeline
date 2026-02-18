import pandas as pd
from src.forecasting.train_forecast import forecast


def test_forecast_shapes():
    df = pd.DataFrame(
        {
            "ds": pd.date_range("2024-01-01", periods=30, freq="D"),
            "events": range(30),
            "users": [100] * 30,
        }
    )
    result = forecast(df, horizon=7)
    assert len(result) == 7
    assert {"ds", "forecast_events"} == set(result.columns)
