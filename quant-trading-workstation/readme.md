⚡ Quant-Engine | High-Frequency Client-Server Trading Workstation

An interactive, high-frequency client-server quantitative trading workstation and matching engine simulator built as a single-file web application.

This workstation demonstrates the inner workings of institutional trading systems—including Level-2 order book dynamics, price-time priority matching, pre-trade risk management, automated strategy execution, and microsecond-level latency tracking.

🌟 Key Features

Real-time Level-2 (L2) Order Book Depth:

Live-updating Bids and Asks stack sorted by price-time priority.

Real-time calculation of Best Bid/Offer (BBO), mid-price, and bid-ask spread.

Automated Client Quant Strategies:

High-Frequency Market Maker: Continuous two-sided liquidity provider strategy with inventory skewing.

SMA Trend Momentum: Moving average breakout client placing aggressive market orders.

Statistical Arbitrage (Mean Reversion): Bollinger Band Z-score deviation strategy.

VWAP Slicer: Institutional parent-order slicer executing child orders over time.

Server Pre-Trade Risk Engine:

Automated order validation including maximum quantity thresholds and price collar checks ($\pm 5\%$ deviation from mid-price).

Live Analytics & Visualization:

High-performance real-time Chart.js tracking Mid-Price and Volume-Weighted Average Price (VWAP).

Mark-to-market position tracking, realized PnL, total order counts, and simulated gateway latency (in microseconds).

Audit & Protocol Streams:

FIX 4.2 / JSON RPC protocol audit log detailing client requests and server responses.

Public trade stream (market tape) broadcasting execution fills.

Architecture & Backend Blueprints:

Built-in interactive architecture diagram explaining low-latency server components.

Complete, copyable backend blueprints in Python (asyncio socket engine) and C++ (std::map limit order book).
