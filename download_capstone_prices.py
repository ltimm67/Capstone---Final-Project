"""Download Capstone 60-month Yahoo Finance adjusted-close prices for SGOV, RXI, PEJ, and MAR.
Window: 2021-10-01 to 2026-10-01 (60 completed monthly observations: Oct 2021 through Sep 2026).
"""

from datetime import date
from pathlib import Path
import yfinance as yf
from curl_cffi import requests

TICKERS = ("SGOV", "RXI", "PEJ", "MAR")
START = "2021-10-01"
END = "2026-10-01"  # Excludes incomplete October 2026 month; yields 60 monthly observations.


def main() -> None:
    out_path = Path(__file__).resolve().parent / "prices.csv"
    session = requests.Session(impersonate="chrome", verify=False)
    data = yf.download(
        list(TICKERS),
        start=START,
        end=END,
        interval="1mo",
        auto_adjust=False,
        progress=False,
        group_by="column",
        session=session,
    )
    adjusted_close = data["Adj Close"].dropna()
    adjusted_close.index = adjusted_close.index.strftime("%Y-%m-%d")
    adjusted_close.index.name = "Date"
    adjusted_close = adjusted_close.loc[:, list(TICKERS)]
    if len(adjusted_close) != 60:
        raise ValueError(f"Expected 60 monthly observations, got {len(adjusted_close)}.")
    adjusted_close.to_csv(out_path, float_format="%.6f")
    print(f"Wrote {out_path} with {len(adjusted_close)} rows ({adjusted_close.index[0]} to {adjusted_close.index[-1]}).")
    print(f"Download date: {date.today().isoformat()}")


if __name__ == "__main__":
    main()
