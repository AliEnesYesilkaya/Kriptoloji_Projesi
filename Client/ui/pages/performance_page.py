
import tkinter as tk

from Client.ui.base_page import BasePage


class PerformancePage(BasePage):

    def __init__(self, parent, colors):
        super().__init__(parent, colors)

        self.create_performance_interface()

    def create_performance_interface(self):

        stats = tk.Frame(
            self,
            bg=self.colors["background"]
        )

        stats.pack(fill="x", pady=(0, 15))

        for column in range(3):
            stats.grid_columnconfigure(column, weight=1)

        self.create_stat_card(
            stats,
            "Anahtar Uretim Suresi",
            "-- ms",
            "Olcum bekleniyor"
        ).grid(row=0, column=0, padx=5, sticky="ew")

        self.create_stat_card(
            stats,
            "Anahtar Degisim Suresi",
            "-- ms",
            "Olcum bekleniyor"
        ).grid(row=0, column=1, padx=5, sticky="ew")

        self.create_stat_card(
            stats,
            "Ortalama Paket Boyutu",
            "-- byte",
            "Olcum bekleniyor"
        ).grid(row=0, column=2, padx=5, sticky="ew")

        chart_card = self.create_card(
            self,
            "ALGORITMA PERFORMANS KARSILASTIRMASI"
        )

        chart_card.pack(fill="both", expand=True)

        chart = tk.Canvas(
            chart_card,
            bg=self.colors["panel"],
            highlightthickness=0
        )

        chart.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        chart.bind(
            "<Configure>",
            lambda event: self.draw_chart(chart, event)
        )

    def draw_chart(self, chart, event):

        chart.delete("all")

        width = event.width
        height = event.height

        chart.create_text(
            width / 2,
            height / 2 - 20,
            text="Performans grafikleri icin olcum verisi bekleniyor.",
            fill=self.colors["muted"],
            font=("Arial", 15)
        )

        chart.create_text(
            width / 2,
            height / 2 + 15,
            text="Algoritmalar 10 tekrar uzerinden karsilastirilacak.",
            fill=self.colors["cyan"],
            font=("Arial", 12)
        )

