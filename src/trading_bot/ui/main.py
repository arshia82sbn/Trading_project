import os
import tkinter as tk
from tkinter import messagebox
from typing import Any, Dict, Optional

import customtkinter as ctk
from PIL import Image, ImageTk

from ..api.facade import TradingBotFacade


class TradingApp(ctk.CTk):  # type: ignore[misc]
    """Main GUI application for the Trading Bot."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Trading Chart App")
        self.geometry("1000x700")
        ctk.set_appearance_mode("dark")
        self.minsize(800, 500)
        self.maxsize(1200, 900)

        # Assets path
        self.assets_dir = os.path.join(os.path.dirname(__file__), 'assets')

        # Logo icon
        try:
            logo_path = os.path.join(self.assets_dir, 'logo.png')
            logo_image = Image.open(logo_path)
            logo_icon = ImageTk.PhotoImage(logo_image)
            self.iconphoto(False, logo_icon)
            self.after(250, lambda: self.iconphoto(False, logo_icon))
        except Exception as e:
            print(f"Could not load logo: {e}")

        # Variables for user input
        self.csv_path = ''
        self.selected_year = tk.StringVar(value="2023")
        self.ma_period1 = ctk.StringVar(value="20")
        self.ma_period2 = ctk.StringVar(value="50")
        self.macd_short = ctk.StringVar(value="12")
        self.macd_long = ctk.StringVar(value="26")
        self.macd_signal = ctk.StringVar(value="9")
        self.stochastic_k = ctk.StringVar(value="14")
        self.stochastic_d = ctk.StringVar(value="3")
        self.stochastic_smoothing = ctk.StringVar(value="3")
        self.indicators = {
            "moving_average1": tk.BooleanVar(value=False),
            "moving_average2": tk.BooleanVar(value=False),
            "macd": tk.BooleanVar(value=False),
            "stochastic": tk.BooleanVar(value=False)
        }

        self.balance = ctk.StringVar(value="1000")
        self.leverage = ctk.StringVar(value="1")
        self.month = ctk.StringVar(value="1")
        self.rr = ctk.StringVar(value="2")
        self.stoploss = ctk.StringVar(value="50")
        self.risk = ctk.StringVar(value="0.01")
        self.file_label: Optional[ctk.CTkLabel] = None

        # Facade initialization
        self.facade = TradingBotFacade()

        # Layout
        self.create_widgets()

    def create_widgets(self) -> None:
        """Creates the GUI components."""
        # Session selector
        ctk.CTkLabel(self, text="Session:", font=('arial', 15, 'bold')).place(x=650, y=15)
        self.session = ctk.CTkComboBox(
            self, values=['Tokyo', 'NewYork', 'Sydney', 'London'],
            border_color="#404040", fg_color="#0093E9"
        ).place(x=720, y=15)

        # Trade parameters
        params_config = [
            ("RR", self.rr, 100),
            ("Stoploss", self.stoploss, 180),
            ("Risk Per Trade", self.risk, 260),
            ("Month", self.month, 340),
            ("Balance", self.balance, 420),
            ("Leverage", self.leverage, 500)
        ]

        for label, var, y in params_config:
            ctk.CTkLabel(self, text=label, font=('arial', 15, 'bold')).place(x=650, y=y-30)
            ctk.CTkEntry(self, textvariable=var).place(x=650, y=y)

        # Year selection
        ctk.CTkLabel(self, text="Select the year:").place(x=10, y=15)
        years = [str(y) for y in range(2000, 2024)] + ["2024 jan", "2024 feb", "2024 mar"]
        self.year_combo = ctk.CTkComboBox(
            self, values=years, variable=self.selected_year,
            command=self.browse_year, border_color="#404040", fg_color="#0093E9"
        ).place(x=160, y=15)

        # Moving Averages
        ctk.CTkCheckBox(self, text="Moving Average 1", variable=self.indicators["moving_average1"]).place(x=10, y=70)
        ctk.CTkEntry(self, textvariable=self.ma_period1).place(x=160, y=70)
        ctk.CTkLabel(self, text="Period 1", font=('arial', 15, 'bold')).place(x=320, y=70)

        ctk.CTkCheckBox(self, text="Moving Average 2", variable=self.indicators["moving_average2"]).place(x=10, y=120)
        ctk.CTkEntry(self, textvariable=self.ma_period2).place(x=160, y=120)
        ctk.CTkLabel(self, text="Period 2", font=('arial', 15, 'bold')).place(x=320, y=120)

        # MACD
        ctk.CTkCheckBox(self, text="MACD", variable=self.indicators["macd"]).place(x=10, y=190)
        ctk.CTkEntry(self, textvariable=self.macd_short).place(x=160, y=190)
        ctk.CTkEntry(self, textvariable=self.macd_long).place(x=310, y=190)
        ctk.CTkEntry(self, textvariable=self.macd_signal).place(x=460, y=190)
        ctk.CTkLabel(self, text="Short", font=('arial', 12, 'bold')).place(x=170, y=165)
        ctk.CTkLabel(self, text="Long", font=('arial', 12, 'bold')).place(x=320, y=165)
        ctk.CTkLabel(self, text="Signal", font=('arial', 12, 'bold')).place(x=470, y=165)

        # Stochastic
        ctk.CTkCheckBox(self, text="Stochastic", variable=self.indicators["stochastic"]).place(x=10, y=270)
        ctk.CTkEntry(self, textvariable=self.stochastic_k).place(x=160, y=270)
        ctk.CTkEntry(self, textvariable=self.stochastic_d).place(x=310, y=270)
        ctk.CTkEntry(self, textvariable=self.stochastic_smoothing).place(x=460, y=270)

        # Result area (placeholder)
        ctk.CTkLabel(self, text="Results", width=600, height=220, font=('arial', 20, 'bold'),
                     corner_radius=20, fg_color="#404040", justify="center", anchor="n").place(x=10, y=330)

        # Run button
        ctk.CTkButton(self, text="Run Analysis", command=self.run_analysis).place(x=780, y=600)

    def browse_year(self, year: str) -> None:
        """Maps selected year to CSV file path."""
        base_csv_path = "gold csv files"
        filename = f"{year}.csv"
        self.csv_path = os.path.join(base_csv_path, filename)

        if self.file_label:
            self.file_label.configure(text=f"Selected: {year}")
        else:
            self.file_label = ctk.CTkLabel(self, text=f"Selected: {year}")
            self.file_label.place(x=320, y=15)

    def run_analysis(self) -> None:
        """Collects parameters and triggers analysis via Facade."""
        if not self.csv_path:
            # Try default if not selected
            self.browse_year(self.selected_year.get())
            if not os.path.exists(self.csv_path):
                messagebox.showerror("Error", "Please select a valid year/CSV file!")
                return

        try:
            params: Dict[str, Any] = {
                "balance": float(self.balance.get()),
                "leverage": float(self.leverage.get()),
                "risk": float(self.risk.get()),
                "rr": float(self.rr.get()),
                "stoploss": float(self.stoploss.get()),
                "month": int(self.month.get()),
                "year": int(self.selected_year.get().split()[0]) # Handle '2024 jan'
            }

            if self.indicators["moving_average1"].get():
                params["moving_average1"] = int(self.ma_period1.get())
            if self.indicators["moving_average2"].get():
                params["moving_average2"] = int(self.ma_period2.get())
            if self.indicators["macd"].get():
                params["macd"] = {
                    "short_period": int(self.macd_short.get()),
                    "long_period": int(self.macd_long.get()),
                    "signal_period": int(self.macd_signal.get())
                }
            if self.indicators["stochastic"].get():
                params["stochastic"] = {
                    "k_period": int(self.stochastic_k.get()),
                    "d_period": int(self.stochastic_d.get()),
                    "smoothing_factor": int(self.stochastic_smoothing.get())
                }

            self.facade.process_and_plot(self.csv_path, params)

        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid input: {e}")
        except Exception as e:
            messagebox.showerror("Analysis Error", f"An error occurred: {e}")

if __name__ == "__main__":
    app = TradingApp()
    app.mainloop()
