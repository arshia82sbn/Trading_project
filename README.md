# 📈 AI-Based Trading Bot with GUI and Chart Analysis

This project is a complete **Python-based trading assistant** that combines:

- A modern **graphical user interface (GUI)** built with `CustomTkinter`
- Powerful **charting and indicator visualizations** using `Plotly`
- Support for **technical analysis algorithms** like Moving Average, MACD, and Stochastic
- A clean, professional package structure following modern Python standards

## 🧠 Project Overview

This application allows users to:
- Interact through a user-friendly **GUI** to select indicators
- Display interactive **candlestick charts** from CSV data
- Apply **technical indicators** for trading analysis
- View backtesting results with balance and profit/loss calculations

## 🧩 Project Structure

The project has been refactored into a professional package:

```
📁 trading-app
├── 📂 src
│   └── 📂 legacypkg
│       ├── 📂 api          # Public API (Facade pattern)
│       ├── 📂 core         # Business logic (Indicators, Signals, Trading)
│       ├── 📂 infra        # I/O and Visualization (CSV, Plotly)
│       └── 📂 models       # Data models and constants
├── 📂 tests                # Pytest unit tests
├── pyproject.toml          # Modern metadata and build system config
├── README.md               # Project documentation
└── CHANGELOG.md            # Project history
```

## 🚀 Getting Started

### Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install .
```

For development:
```bash
pip install -e ".[dev]"
```

### Running the App

```bash
python UI.py
```

## 🧮 Supported Technical Indicators

### 1. 📊 Moving Average (MA)
- Simple Moving Average (SMA)
- Exponential Moving Average (EMA)

### 2. 📉 MACD (Moving Average Convergence Divergence)
- Detects changes in momentum.

### 3. 🔄 Stochastic Oscillator
- Identifying overbought/oversold conditions.

## 🛠️ Development

### Running Tests
```bash
pytest
```

### Linting and Formatting
```bash
ruff check .
black .
```

### Type Checking
```bash
mypy src
```
