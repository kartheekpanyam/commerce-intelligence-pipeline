"""
Daily forecast job pulling aggregated features from Snowflake and writing predictions back.
Uses Prophet and XGBoost; simple ensemble average for demo.
"""

import argparse
import os
from datetime import date

import pandas as pd
from prophet import Prophet
from snowflake.connector import connect
from xgboost import XGBRegressor


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="Forecast date (YYYY-MM-DD)", default=date.today().isoformat())
    parser.add_argument("--horizon", type=int, default=14)
    return parser.parse_args()


def snowflake_conn():
    return connect(
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE", "ANALYTICS_WH"),
        database=os.getenv("SNOWFLAKE_DB", "ANALYTICS"),
        schema=os.getenv("SNOWFLAKE_SCHEMA", "PUBLIC"),
    )


def fetch_training_df(con):
    query = """
    SELECT ds, events, users
    FROM forecast_features_daily
    WHERE ds >= dateadd('day', -120, current_date())
    ORDER BY ds;
    """
    return pd.read_sql(query, con)


def fit_prophet(df):
    m = Prophet(interval_width=0.8, weekly_seasonality=True, daily_seasonality=False)
    m.fit(df.rename(columns={"events": "y", "ds": "ds"}))
    future = m.make_future_dataframe(periods=14)
    return m, future


def fit_xgb(df):
    train = df.copy()
    train["dayofweek"] = pd.to_datetime(train["ds"]).dt.dayofweek
    train["trend"] = range(len(train))
    X = train[["users", "dayofweek", "trend"]]
    y = train["events"]
    model = XGBRegressor(
        n_estimators=200,
        max_depth=4,
        learning_rate=0.08,
        subsample=0.8,
        colsample_bytree=0.8,
    )
    model.fit(X, y)
    return model


def forecast(df, horizon):
    prophet_model, future = fit_prophet(df)
    prophet_forecast = prophet_model.predict(future).tail(horizon)

    xgb_model = fit_xgb(df)
    future_dates = pd.date_range(df["ds"].max(), periods=horizon + 1, inclusive="right")
    xgb_df = pd.DataFrame(
        {
            "ds": future_dates,
            "users": df["users"].tail(horizon).reset_index(drop=True).reindex(range(horizon), method="pad"),
        }
    )
    xgb_df["dayofweek"] = xgb_df["ds"].dt.dayofweek
    xgb_df["trend"] = range(len(df), len(df) + horizon)
    xgb_pred = xgb_model.predict(xgb_df[["users", "dayofweek", "trend"]])

    blended = (prophet_forecast["yhat"].values + xgb_pred) / 2
    return pd.DataFrame({"ds": future_dates, "forecast_events": blended})


def write_back(con, df, forecast_date):
    success = False
    with con.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS forecast_daily (
              ds DATE,
              forecast_events FLOAT,
              run_date DATE
            );
            """
        )
        insert_rows = [(row.ds, float(row.forecast_events), forecast_date) for row in df.itertuples()]
        cur.executemany("INSERT INTO forecast_daily (ds, forecast_events, run_date) VALUES (%s, %s, %s)", insert_rows)
        success = True
    return success


def main():
    args = parse_args()
    with snowflake_conn() as con:
        train_df = fetch_training_df(con)
        predictions = forecast(train_df, args.horizon)
        write_back(con, predictions, args.date)
        print(f"Wrote {len(predictions)} predictions for run_date={args.date}")


if __name__ == "__main__":
    main()
