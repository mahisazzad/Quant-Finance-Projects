import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import skew, kurtosis, normaltest

# -------------------------------
# 1. Download Historical Price Data
# -------------------------------
# yfinance now defaults to auto_adjust=True, so 'Adj Close' may not exist.
# 'Close' is already adjusted for splits/dividends, so we use it.
# If 'Adj Close' exists (when auto_adjust=False), we fallback to that.
ticker = "SPY"  # Example: S&P 500 ETF
data = yf.download(ticker, period="5y")

price_col = 'Adj Close' if 'Adj Close' in data.columns else 'Close'

# -------------------------------
# 2. Compute Daily Returns
# -------------------------------
# Returns measure relative price changes: R_t = (P_t - P_{t-1}) / P_{t-1}
# pct_change() computes this automatically.
data['Return'] = data[price_col].pct_change()

# Drop missing values (first row will be NaN)
returns = data['Return'].dropna()

# Safety check: if returns are empty, stop execution
if returns.empty:
    print("Error: No return data available. Check ticker or data source.")
    exit()

# -------------------------------
# 3. Distribution Statistics
# -------------------------------
# Mean: average return → expected drift
# Variance: dispersion → proxy for risk
# Skewness: asymmetry of distribution (positive skew = long right tail)
# Kurtosis: fat tails relative to normal distribution (high kurtosis = more extreme events)
mean_ret = returns.mean()
var_ret = returns.var()
skew_ret = skew(returns)
kurt_ret = kurtosis(returns)

print(f"\n--- {ticker} Return Statistics ---")
print(f"Mean:     {mean_ret:.6f}")
print(f"Variance: {var_ret:.6f}")
print(f"Skewness: {skew_ret:.6f}")
print(f"Kurtosis: {kurt_ret:.6f}")

# -------------------------------
# 4. Normality Test
# -------------------------------
# Financial models often assume normal returns (e.g., Black-Scholes).
# In reality, returns show skewness and fat tails.
# The D’Agostino-Pearson test checks if data deviates from normal distribution.
stat, p = normaltest(returns)
print(f"\nNormality Test p-value: {p:.4f}")
if p < 0.05:
    print("→ Reject normality: returns are not normally distributed.")
else:
    print("→ Fail to reject normality: returns may be normal.")

# -------------------------------
# 5. Histogram of Returns
# -------------------------------
# Histogram shows empirical distribution of returns.
# Comparing shape to normal distribution highlights skewness/kurtosis visually.
plt.figure(figsize=(10,6))
plt.hist(returns, bins=50, alpha=0.7, color='blue', edgecolor='black')
plt.title(f"{ticker} Daily Returns Distribution")
plt.xlabel("Return")
plt.ylabel("Frequency")
plt.grid(True)
plt.tight_layout()
plt.show()

# -------------------------------
# 6. Return Time-Series
# -------------------------------
# Plotting returns over time shows volatility clustering:
# periods of high volatility tend to cluster together.
plt.figure(figsize=(12,6))
plt.plot(returns.index, returns, label="Daily Returns", color='green')
plt.title(f"{ticker} Daily Returns Time-Series")
plt.xlabel("Date")
plt.ylabel("Return")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# -------------------------------
# 7. Rolling Volatility
# -------------------------------
# Volatility = standard deviation of returns.
# Rolling volatility (e.g., 30-day window) shows how risk evolves over time.
# This is crucial in risk management and portfolio allocation.
data['Rolling Volatility'] = returns.rolling(window=30).std()

plt.figure(figsize=(12,6))
plt.plot(data['Rolling Volatility'], label="30-Day Rolling Volatility", color='red')
plt.title(f"{ticker} Rolling Volatility")
plt.xlabel("Date")
plt.ylabel("Volatility")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()