# 📈 AI-Based Trading Bot

Professional refactor of the original AI-based trading assistant.

## 🚀 Quick Start

### Installation

```bash
pip install .
```

### Running the App

```bash
python -m src.trading_bot.ui.main
```

## 🏗️ Project Structure

- `src/trading_bot/api/`: Public interfaces and Facade.
- `src/trading_bot/core/`: Business logic (Indicators, Trading Engine).
- `src/trading_bot/infra/`: Infrastructure and Data Access.
- `src/trading_bot/models/`: Data models and Configuration.
- `src/trading_bot/ui/`: GUI components.

## 🛠️ Features

- **Modular Indicators**: Easily add new strategies using the Strategy pattern.
- **Robust Engine**: Separate signal generation from trade execution.
- **Interactive UI**: Built with CustomTkinter and Plotly.
- **Type Safety**: Full type hinting and mypy support.

## 🧪 Testing

```bash
pytest
```
