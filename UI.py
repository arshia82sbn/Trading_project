import os
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk
from PIL import Image, ImageTk

from legacypkg.api.facade import TradingBotFacade
from legacypkg.models.data_models import AnalysisParams


class TradingApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Trading Chart App")
        self.geometry("1000x700")
        ctk.set_appearance_mode("dark")
        self.minsize(800, 500)
        self.maxsize(1200, 900)

        # Facade
        self.facade = TradingBotFacade()

        # Logo icon
        logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
        if os.path.exists(logo_path):
            try:
                logo_icon = ImageTk.PhotoImage(Image.open(logo_path))
                self.iconphoto(False, logo_icon)
                self.after(250, lambda: self.iconphoto(False, logo_icon))
            except Exception:
                pass

        # Variables for user input
        self.csv_path = ""
        self.selected_year = 2023
        self.selected_symbol = "EURUSD"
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
            "stochastic": tk.BooleanVar(value=False),
        }

        self.balance = ctk.StringVar(value="100")
        self.leverage = ctk.StringVar(value="1")
        self.month = ctk.StringVar(value="1")
        self.rr = ctk.StringVar(value="2")
        self.stoploss = ctk.StringVar(value="50")
        self.risk = ctk.StringVar(value="1")

        # Result display variables
        self.result_respone1 = ctk.StringVar(value="--")
        self.result_respone2 = ctk.StringVar(value="--")
        self.result_respone3 = ctk.StringVar(value="--")
        self.result_respone4 = ctk.StringVar(value="--")
        self.result_respone5 = ctk.StringVar(value="--")

        # Layout
        self.create_widgets()

    def create_widgets(self) -> None:
        # Session/Symbol selection
        self.session_cb = ctk.CTkComboBox(
            self,
            values=["EURUSD", "USDJPY", "GBPUSD", "AUDUSD"],
            border_color="#404040",
            fg_color="#0093E9",
            dropdown_hover_color="#404040",
            button_hover_color="#404040",
            command=self.symbol_selected,
        )
        self.session_cb.place(x=650, y=15)
        self.session_cb.set("EURUSD")

        # Trading Parameters
        ctk.CTkLabel(self, text="RR", font=("arial", 15, "bold")).place(x=650, y=70)
        ctk.CTkEntry(self, textvariable=self.rr).place(x=650, y=100)

        ctk.CTkLabel(self, text="Stoploss (Pips)", font=("arial", 15, "bold")).place(x=650, y=150)
        ctk.CTkEntry(self, textvariable=self.stoploss).place(x=650, y=180)

        ctk.CTkLabel(self, text="Risk Per Trade (%)", font=("arial", 15, "bold")).place(x=650, y=230)
        ctk.CTkEntry(self, textvariable=self.risk).place(x=650, y=260)

        ctk.CTkLabel(self, text="Month", font=("arial", 15, "bold")).place(x=650, y=310)
        ctk.CTkEntry(self, textvariable=self.month).place(x=650, y=340)

        ctk.CTkLabel(self, text="Balance", font=("arial", 15, "bold")).place(x=650, y=390)
        ctk.CTkEntry(self, textvariable=self.balance).place(x=650, y=420)

        ctk.CTkLabel(self, text="Leverage", font=("arial", 15, "bold")).place(x=650, y=470)
        ctk.CTkEntry(self, textvariable=self.leverage).place(x=650, y=500)

        # File selection
        ctk.CTkLabel(self, text="Select the year:").place(x=10, y=15)
        self.year_select = ctk.CTkComboBox(
            self,
            values=[str(y) for y in range(2000, 2024)],
            border_color="#404040",
            fg_color="#0093E9",
            dropdown_hover_color="#404040",
            button_hover_color="#404040",
            command=self.browse_year,
        )
        self.year_select.place(x=160, y=15)
        self.year_select.set("2023")
        self.browse_year("2023")

        # Indicators Configuration
        ctk.CTkCheckBox(self, text="Moving Average 1", variable=self.indicators["moving_average1"]).place(x=10, y=70)
        ctk.CTkEntry(self, textvariable=self.ma_period1, placeholder_text="Period").place(x=160, y=70)

        ctk.CTkCheckBox(self, text="Moving Average 2", variable=self.indicators["moving_average2"]).place(x=10, y=120)
        ctk.CTkEntry(self, textvariable=self.ma_period2, placeholder_text="Period").place(x=160, y=120)

        # MACD
        ctk.CTkCheckBox(self, text="MACD", variable=self.indicators["macd"]).place(x=10, y=190)
        ctk.CTkEntry(self, textvariable=self.macd_short, placeholder_text="Short").place(x=160, y=190)
        ctk.CTkEntry(self, textvariable=self.macd_long, placeholder_text="Long").place(x=310, y=190)
        ctk.CTkEntry(self, textvariable=self.macd_signal, placeholder_text="Signal").place(x=460, y=190)

        # Stochastic
        ctk.CTkCheckBox(self, text="Stochastic", variable=self.indicators["stochastic"]).place(x=10, y=270)
        ctk.CTkEntry(self, textvariable=self.stochastic_k, placeholder_text="K Period").place(x=160, y=270)
        ctk.CTkEntry(self, textvariable=self.stochastic_d, placeholder_text="D Period").place(x=310, y=270)
        ctk.CTkEntry(self, textvariable=self.stochastic_smoothing, placeholder_text="Smooth").place(x=460, y=270)

        # Result Section
        ctk.CTkLabel(
            self,
            text="Results",
            width=600,
            height=220,
            font=("arial", 20, "bold"),
            corner_radius=20,
            fg_color="#404040",
            justify="center",
            anchor="n",
        ).place(x=10, y=330)

        # Labels for notes and values
        ctk.CTkLabel(self, text="Total Trades:", font=("arial", 15, "bold"), fg_color="#404040").place(x=20, y=360)
        ctk.CTkLabel(self, text="Final Balance:", font=("arial", 15, "bold"), fg_color="#404040").place(x=20, y=400)
        ctk.CTkLabel(self, text="Profit/Loss:", font=("arial", 15, "bold"), fg_color="#404040").place(x=20, y=440)
        ctk.CTkLabel(self, text="Win Rate:", font=("arial", 15, "bold"), fg_color="#404040").place(x=20, y=480)
        ctk.CTkLabel(self, text="Max Drawdown:", font=("arial", 15, "bold"), fg_color="#404040").place(x=20, y=520)

        ctk.CTkLabel(self, textvariable=self.result_respone1, font=("arial", 15), fg_color="#404040").place(
            x=200, y=360
        )
        ctk.CTkLabel(self, textvariable=self.result_respone2, font=("arial", 15), fg_color="#404040").place(
            x=200, y=400
        )
        ctk.CTkLabel(self, textvariable=self.result_respone3, font=("arial", 15), fg_color="#404040").place(
            x=200, y=440
        )
        ctk.CTkLabel(self, textvariable=self.result_respone4, font=("arial", 15), fg_color="#404040").place(
            x=200, y=480
        )
        ctk.CTkLabel(self, textvariable=self.result_respone5, font=("arial", 15), fg_color="#404040").place(
            x=200, y=520
        )

        # Run button
        ctk.CTkButton(self, text="Run Analysis", command=self.run_analysis).place(x=780, y=600)

    def symbol_selected(self, symbol: str) -> None:
        self.selected_symbol = symbol

    def browse_year(self, year: str) -> None:
        self.selected_year = int(year)
        csv_file = f"gold csv files/{year}.csv"
        if os.path.exists(csv_file):
            self.csv_path = csv_file
            if hasattr(self, "file_label"):
                self.file_label.configure(text=f"Selected: {year}")
            else:
                self.file_label = ctk.CTkLabel(self, text=f"Selected: {year}")
                self.file_label.place(x=320, y=15)
        else:
            messagebox.showwarning("Warning", f"Data file for year {year} not found!")

    def run_analysis(self) -> None:
        if not self.csv_path:
            messagebox.showerror("Error", "Please select a year/CSV file!")
            return

        try:
            params = AnalysisParams(
                balance=float(self.balance.get()),
                leverage=float(self.leverage.get()),
                risk=float(self.risk.get()),
                rr=float(self.rr.get()),
                stoploss=float(self.stoploss.get()),
                month=int(self.month.get()),
                year=self.selected_year,
                symbol=self.selected_symbol,
            )

            if self.indicators["moving_average1"].get():
                params.moving_average1 = int(self.ma_period1.get())
            if self.indicators["moving_average2"].get():
                params.moving_average2 = int(self.ma_period2.get())

            if self.indicators["macd"].get():
                params.macd = {
                    "short_period": int(self.macd_short.get()),
                    "long_period": int(self.macd_long.get()),
                    "signal_period": int(self.macd_signal.get()),
                }

            if self.indicators["stochastic"].get():
                params.stochastic = {
                    "k_period": int(self.stochastic_k.get()),
                    "d_period": int(self.stochastic_d.get()),
                    "smoothing_factor": int(self.stochastic_smoothing.get()),
                }

            trades_df, _ = self.facade.run_analysis_and_plot(self.csv_path, params)

            # Update results UI
            if not trades_df.empty:
                self.result_respone1.set(str(len(trades_df)))
                final_balance = trades_df["balance_after_trade"].iloc[-1]
                self.result_respone2.set(f"{final_balance:.2f}")
                self.result_respone3.set(f"{final_balance - params.balance:.2f}")
                win_rate = (len(trades_df[trades_df["profit_loss"] > 0]) / len(trades_df)) * 100
                self.result_respone4.set(f"{win_rate:.1f}%")
                self.result_respone5.set("N/A")  # Placeholder for Max Drawdown
            else:
                self.result_respone1.set("0")
                self.result_respone2.set(f"{params.balance:.2f}")
                self.result_respone3.set("0.00")
                self.result_respone4.set("0%")
                self.result_respone5.set("0%")

        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    app = TradingApp()
    app.mainloop()
