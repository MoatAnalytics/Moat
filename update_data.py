from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import json
import random
import threading
import time
import pandas as pd
import yfinance as yf

tickers_list = ["NOW","TDG","VEEV","CRM"]

# Remove duplicates (many tickers appear several times) while keeping order
tickers_list = list(dict.fromkeys(tickers_list))

# --- Rate-limit settings ---------------------------------------------------
MAX_WORKERS = 3            # few parallel workers
MIN_REQUEST_INTERVAL = 0.6 # min seconds between ANY two Yahoo requests (global)
MAX_RETRIES = 5            # retries per request when rate limited
BACKOFF_BASE = 30          # seconds; doubles each retry (30, 60, 120, ...)
PASS_COOLDOWN = 300        # seconds to wait before re-trying failed tickers
MAX_PASSES = 3             # full passes over tickers that failed


class RateLimitExhausted(Exception):
    pass


_lock = threading.Lock()
_next_slot = 0.0  # earliest time the next request may be sent


def _is_rate_limit(exc):
    name = type(exc).__name__
    msg = str(exc).lower()
    return (
        "ratelimit" in name.lower()
        or "too many requests" in msg
        or "429" in msg
        or "rate limit" in msg
    )


def call_with_retry(fn):
    """Run a yfinance call through a global throttle; back off on rate limits."""
    global _next_slot
    for attempt in range(MAX_RETRIES + 1):
        # Global throttle (also used as a shared cooldown for all threads)
        with _lock:
            now = time.monotonic()
            wait = max(0.0, _next_slot - now)
            _next_slot = max(now, _next_slot) + MIN_REQUEST_INTERVAL + random.uniform(0, 0.3)
        if wait:
            time.sleep(wait)
        try:
            return fn()
        except Exception as e:
            if not _is_rate_limit(e):
                raise
            if attempt == MAX_RETRIES:
                raise RateLimitExhausted(str(e))
            delay = BACKOFF_BASE * (2 ** attempt) + random.uniform(0, 5)
            print(f"Rate limited, pausing all workers for {delay:.0f}s...")
            with _lock:  # make every thread wait out the cooldown
                _next_slot = max(_next_slot, time.monotonic() + delay)


def subtract_months(dt, months):
    year = dt.year - (months // 12)
    month = dt.month - (months % 12)
    if month <= 0:
        month += 12
        year -= 1
    days_in_month = [
        31,
        29
        if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)
        else 28,
        31,
        30,
        31,
        30,
        31,
        31,
        30,
        31,
        30,
        31,
    ]
    day = min(dt.day, days_in_month[month - 1])
    return dt.replace(year=year, month=month, day=day)


# Calculate historical milestone dates relative to today
today = datetime.utcnow()
date_1m = subtract_months(today, 1)
date_6m = subtract_months(today, 6)
date_12m = subtract_months(today, 12)
date_36m = subtract_months(today, 36)


def fetch_ticker_data(ticker_symbol):
    print(f"Processing {ticker_symbol}...")
    ticker = yf.Ticker(ticker_symbol)

    # 1. Fetch info dictionary
    try:
        info = call_with_retry(lambda: ticker.info)
    except RateLimitExhausted:
        raise
    except Exception as e:
        print(f"Could not fetch info for {ticker_symbol}: {e}")
        info = {}

    trailing_pe = info.get("trailingPE")
    forward_pe = info.get("forwardPE")
    enterprise_value = info.get("enterpriseValue")
    dividend_yield = info.get("dividendYield")
    total_cash_fallback = info.get("totalCash")

    # New Datapoints from info
    fifty_two_week_high = info.get("fiftyTwoWeekHigh")
    fifty_two_week_low = info.get("fiftyTwoWeekLow")
    price_to_book = info.get("priceToBook")
    total_debt = info.get("totalDebt")
    total_revenue = info.get("totalRevenue")
    operating_margins = info.get("operatingMargins")
    profit_margins = info.get("profitMargins")
    return_on_assets = info.get("returnOnAssets")
    return_on_equity = info.get("returnOnEquity")
    
    # Free Cash Flow (Current TTM)
    free_cash_flow = info.get("freeCashflow")
    if free_cash_flow is None:
        try:
            cf = call_with_retry(lambda: ticker.cash_flow)
            if not cf.empty and "Free Cash Flow" in cf.index:
                free_cash_flow = float(cf.loc["Free Cash Flow"].iloc[0])
            elif (
                not cf.empty
                and "Operating Cash Flow" in cf.index
                and "Capital Expenditure" in cf.index
            ):
                ocf = cf.loc["Operating Cash Flow"].iloc[0]
                capex = cf.loc["Capital Expenditure"].iloc[0]
                free_cash_flow = float(ocf + capex)
        except RateLimitExhausted:
            raise
        except Exception:
            pass

    # 2. Get Balance Sheet metrics
    cash_equivalents = "N/A"
    short_term_investments = "N/A"
    total_liabilities = "N/A"

    try:
        bs = call_with_retry(lambda: ticker.balance_sheet)
        if not bs.empty:
            for label in [
                "Cash And Cash Equivalents",
                "Cash Cash Equivalents And Short Term Investments",
            ]:
                if label in bs.index:
                    val = bs.loc[label].iloc[0]
                    if val is not None and not (
                        isinstance(val, float) and str(val) == "nan"
                    ):
                        cash_equivalents = float(val)
                        break
            if cash_equivalents == "N/A" and total_cash_fallback is not None:
                cash_equivalents = float(total_cash_fallback)

            for label in ["Other Short Term Investments", "Short Term Investments"]:
                if label in bs.index:
                    val = bs.loc[label].iloc[0]
                    if val is not None and not (
                        isinstance(val, float) and str(val) == "nan"
                    ):
                        short_term_investments = float(val)
                        break

            for label in [
                "Total Liabilities Net Minority Interest",
                "Total Liabilities",
            ]:
                if label in bs.index:
                    val = bs.loc[label].iloc[0]
                    if val is not None and not (
                        isinstance(val, float) and str(val) == "nan"
                    ):
                        total_liabilities = float(val)
                        break
    except RateLimitExhausted:
        raise
    except Exception as e:
        print(f"Could not fetch balance sheet for {ticker_symbol}: {e}")

    # 3. Annual Sales and EBIT (last three fiscal years, most recent first)
    annual_sales = {f"sales_y{i}": "N/A" for i in (1, 2, 3)}
    annual_ebit = {f"ebit_y{i}": "N/A" for i in (1, 2, 3)}
    fiscal_years = {f"fiscal_year_y{i}": "N/A" for i in (1, 2, 3)}

    try:
        inc = call_with_retry(lambda: ticker.income_stmt)
        if inc is not None and not inc.empty:
            inc = inc.sort_index(axis=1, ascending=False)  # newest column first

            def pick(labels, col):
                for label in labels:
                    if label in inc.index:
                        val = inc.loc[label, col]
                        if pd.notna(val):
                            return float(val)
                return "N/A"

            for i, col in enumerate(list(inc.columns)[:3], start=1):
                fiscal_years[f"fiscal_year_y{i}"] = pd.Timestamp(col).strftime("%Y-%m-%d")
                annual_sales[f"sales_y{i}"] = pick(["Total Revenue", "Operating Revenue"], col)
                annual_ebit[f"ebit_y{i}"] = pick(["EBIT", "Operating Income"], col)
    except RateLimitExhausted:
        raise
    except Exception as e:
        print(f"Could not fetch income statement for {ticker_symbol}: {e}")

    # 4. Historical Prices using auto_adjust=True (the 'Close' column is already adjusted)
    last_adj_close = "N/A"
    adj_close_1m = "N/A"
    adj_close_6m = "N/A"
    adj_close_12m = "N/A"
    adj_close_36m = "N/A"

    try:
        hist = call_with_retry(lambda: ticker.history(period="4y", auto_adjust=True))
        if not hist.empty and "Close" in hist.columns:
            last_adj_close = float(hist["Close"].iloc[-1])

            def get_price_at_date(target_dt):
                target_ts = pd.Timestamp(target_dt)
                if hist.index.tz is not None and target_ts.tz is None:
                    target_ts = target_ts.tz_localize(hist.index.tz)
                sub_hist = hist[hist.index <= target_ts]
                if not sub_hist.empty:
                    return float(sub_hist["Close"].iloc[-1])
                return float(hist["Close"].iloc[0])

            adj_close_1m = get_price_at_date(date_1m)
            adj_close_6m = get_price_at_date(date_6m)
            adj_close_12m = get_price_at_date(date_12m)
            adj_close_36m = get_price_at_date(date_36m)
    except RateLimitExhausted:
        raise
    except Exception as e:
        print(f"Could not fetch historical prices for {ticker_symbol}: {e}")

    # 5. Analyst forecasts: current fiscal year ("0y") and next fiscal year ("+1y")
    sales_forecast_cy = "N/A"
    sales_forecast_ny = "N/A"
    eps_forecast_cy = "N/A"
    eps_forecast_ny = "N/A"

    def pick_estimate(df, period):
        if df is not None and not df.empty and period in df.index and "avg" in df.columns:
            val = df.loc[period, "avg"]
            if pd.notna(val):
                return float(val)
        return "N/A"

    try:
        rev_est = call_with_retry(lambda: ticker.revenue_estimate)
        sales_forecast_cy = pick_estimate(rev_est, "0y")
        sales_forecast_ny = pick_estimate(rev_est, "+1y")
    except RateLimitExhausted:
        raise
    except Exception as e:
        print(f"Could not fetch revenue estimates for {ticker_symbol}: {e}")

    try:
        eps_est = call_with_retry(lambda: ticker.earnings_estimate)
        eps_forecast_cy = pick_estimate(eps_est, "0y")
        eps_forecast_ny = pick_estimate(eps_est, "+1y")
    except RateLimitExhausted:
        raise
    except Exception as e:
        print(f"Could not fetch EPS estimates for {ticker_symbol}: {e}")

    # Return all compiled metrics
    return {
        "ticker": ticker_symbol,
        "trailing_pe": (
            round(trailing_pe, 2) if trailing_pe is not None else "N/A"
        ),
        "forward_pe": round(forward_pe, 2) if forward_pe is not None else "N/A",
        "enterprise_value": enterprise_value,
        "dividend_yield": (
            round(dividend_yield * 100, 2) if dividend_yield is not None else "N/A"
        ),
        "fifty_two_week_high": (
            round(fifty_two_week_high, 2) if fifty_two_week_high is not None else "N/A"
        ),
        "fifty_two_week_low": (
            round(fifty_two_week_low, 2) if fifty_two_week_low is not None else "N/A"
        ),
        "price_to_book": (
            round(price_to_book, 2) if price_to_book is not None else "N/A"
        ),
        "total_debt": total_debt if total_debt is not None else "N/A",
        "total_revenue": total_revenue if total_revenue is not None else "N/A",
        "operating_margins": (
            round(operating_margins * 100, 2) if operating_margins is not None else "N/A"
        ),
        "profit_margins": (
            round(profit_margins * 100, 2) if profit_margins is not None else "N/A"
        ),
        "return_on_assets": (
            round(return_on_assets * 100, 2) if return_on_assets is not None else "N/A"
        ),
        "return_on_equity": (
            round(return_on_equity * 100, 2) if return_on_equity is not None else "N/A"
        ),
        "cash_and_equivalents": cash_equivalents,
        "short_term_investments": short_term_investments,
        "total_liabilities": total_liabilities,
        "free_cash_flow": free_cash_flow,
        "last_adj_close": last_adj_close,
        "adj_close_1m": adj_close_1m,
        "adj_close_6m": adj_close_6m,
        "adj_close_12m": adj_close_12m,
        "adj_close_36m": adj_close_36m,
        "sales_forecast_current_fy": sales_forecast_cy,
        "sales_forecast_next_fy": sales_forecast_ny,
        "eps_forecast_current_fy": eps_forecast_cy,
        "eps_forecast_next_fy": eps_forecast_ny,
        **fiscal_years,
        **annual_sales,
        **annual_ebit,
    }


def run_pass(tickers):
    results, failed = {}, []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(fetch_ticker_data, t): t for t in tickers}
        for fut in as_completed(futures):
            t = futures[fut]
            try:
                results[t] = fut.result()
            except Exception as e:
                print(f"Failed {t}: {e}")
                failed.append(t)
    return results, failed


if __name__ == "__main__":
    all_results = {}
    pending = tickers_list
    for n in range(1, MAX_PASSES + 1):
        res, pending = run_pass(pending)
        all_results.update(res)
        if not pending:
            break
        if n < MAX_PASSES:
            print(f"{len(pending)} tickers failed; cooling down {PASS_COOLDOWN}s before retry...")
            time.sleep(PASS_COOLDOWN)

    if pending:
        print(f"WARNING: still failed after {MAX_PASSES} passes: {pending}")

    stocks_data = [all_results[t] for t in tickers_list if t in all_results]

    output_data = {
        "last_updated": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        "stocks": stocks_data,
    }

    with open("data.json", "w") as f:
        json.dump(output_data, f, indent=4)

    print("Successfully updated data.json with new financial metrics.")
