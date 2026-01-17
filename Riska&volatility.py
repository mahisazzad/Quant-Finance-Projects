import yfinance as yf
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import dash
from dash import dcc, html
import plotly.express as px

# -----------------------------
# Config
# -----------------------------
TICKERS = ["AAPL", "MSFT", "GOOG"]
START = "2020-01-01"
END = "2025-01-01"
WINDOW = 30
RISK_FREE = 0.02  # annual

# -----------------------------
# Step 1: Download financial data
# -----------------------------
raw_data = yf.download(TICKERS, start=START, end=END)
print("\n[DEBUG] raw_data columns:", raw_data.columns)

# Extract Close prices (since Adj Close not available)
if isinstance(raw_data.columns, pd.MultiIndex):
    data = raw_data.loc[:, raw_data.columns.get_level_values(0) == "Close"]
    data.columns = data.columns.droplevel(0)  # flatten to ticker names
else:
    data = raw_data[["Close"]]

data = data.dropna(how="all")
print("[DEBUG] close shape:", data.shape)
print("[DEBUG] close head:\n", data.head())

# -----------------------------
# Step 2: Compute returns
# -----------------------------
returns = data.pct_change().dropna(how="all")
print("\n[DEBUG] returns shape:", returns.shape)
print("[DEBUG] returns head:\n", returns.head())

# -----------------------------
# Step 3: Rolling Volatility
# -----------------------------
rolling_vol = returns.rolling(window=WINDOW).std() * np.sqrt(252)
rolling_vol = rolling_vol.dropna(how="all")
print("\n[DEBUG] rolling_vol shape:", rolling_vol.shape)
print("[DEBUG] rolling_vol head:\n", rolling_vol.head())

if not rolling_vol.empty:
    plt.figure(figsize=(10,6))
    for col in rolling_vol.columns:
        series = rolling_vol[col].dropna()
        if not series.empty:
            plt.plot(series.index, series.values, label=col)
    plt.title(f"Rolling Volatility ({WINDOW}-day window)")
    plt.xlabel("Date")
    plt.ylabel("Volatility")
    plt.legend()
    plt.tight_layout()
    plt.show()
else:
    print("[WARN] Rolling volatility is empty—skipping plot.")

# -----------------------------
# Step 4: Histograms of Returns
# -----------------------------
if not returns.empty:
    plt.figure(figsize=(12,6))
    cols = list(returns.columns)
    for i, col in enumerate(cols, 1):
        plt.subplot(1, len(cols), i)
        sns.histplot(returns[col].dropna(), bins=50, kde=True)
        plt.title(f"{col} Returns Distribution")
    plt.tight_layout()
    plt.show()
else:
    print("[WARN] Returns are empty—skipping histograms.")

# -----------------------------
# Step 5: Sharpe Ratios
# -----------------------------
sharpe_ratios = {}
for col in returns.columns:
    mean_return = returns[col].mean() * 252
    vol = returns[col].std() * np.sqrt(252)
    print(f"[DEBUG] {col}: mean={mean_return:.6f}, vol={vol:.6f}")
    if vol and not np.isnan(vol) and vol > 0:
        sharpe_ratios[col] = (mean_return - RISK_FREE) / vol

print("\nSharpe Ratios:", sharpe_ratios)

# -----------------------------
# Step 6: Interactive Dashboard
# -----------------------------
app = dash.Dash(__name__)

# Rolling volatility plot
if not rolling_vol.empty:
    fig_vol = px.line(rolling_vol, title=f"Rolling Volatility ({WINDOW}-day)",
                      labels={"value":"Volatility", "index":"Date"})
else:
    fig_vol = px.line(title=f"Rolling Volatility ({WINDOW}-day)")
    fig_vol.add_annotation(text="No data to display", xref="paper", yref="paper",
                           x=0.5, y=0.5, showarrow=False)

# Histogram plot
if not returns.empty:
    melted = returns.melt(var_name="Asset", value_name="Return")
    fig_hist = px.histogram(melted, x="Return", color="Asset", barmode="overlay",
                            nbins=50, title="Returns Distribution")
else:
    fig_hist = px.histogram(pd.DataFrame({"Return": []}), x="Return", title="Returns Distribution")
    fig_hist.add_annotation(text="No data to display", xref="paper", yref="paper",
                            x=0.5, y=0.5, showarrow=False)

# Sharpe Ratio bar chart
sharpe_df = pd.DataFrame({"Asset": list(sharpe_ratios.keys()),
                          "Sharpe Ratio": list(sharpe_ratios.values())})
if not sharpe_df.empty:
    fig_sharpe = px.bar(sharpe_df, x="Asset", y="Sharpe Ratio", title="Sharpe Ratios")
else:
    fig_sharpe = px.bar(pd.DataFrame({"Asset": [], "Sharpe Ratio": []}),
                        x="Asset", y="Sharpe Ratio", title="Sharpe Ratios")
    fig_sharpe.add_annotation(text="No data to display", xref="paper", yref="paper",
                              x=0.5, y=0.5, showarrow=False)

app.layout = html.Div([
    html.H1("Risk Metrics Dashboard"),
    html.Div(f"Tickers: {', '.join(TICKERS)} | Date range: {START} → {END} | Window: {WINDOW} days"),
    dcc.Graph(figure=fig_vol),
    dcc.Graph(figure=fig_hist),
    dcc.Graph(figure=fig_sharpe),
])

if __name__ == "__main__":
    print("\n[INFO] Dash is running at http://127.0.0.1:8050/")
    app.run(debug=True)