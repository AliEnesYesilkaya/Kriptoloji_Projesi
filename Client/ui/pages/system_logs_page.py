
import customtkinter as ctk

from Client.ui.base_page import BasePage


class SystemLogsPage(BasePage):

    def __init__(self, parent, colors):
        super().__init__(parent, colors)

        self.create_logs_interface()

    def create_logs_interface(self):

        summary = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        summary.pack(fill="x", pady=(0, 15))

        for column in range(3):
            summary.grid_columnconfigure(column, weight=1)

        self.create_stat_card(
            summary,
            "Toplam Kayit",
            "0",
            "Kayit bekleniyor"
        ).grid(row=0, column=0, padx=5, sticky="ew")

        self.create_stat_card(
            summary,
            "Bilgi",
            "0",
            "Bilgilendirme kaydi"
        ).grid(row=0, column=1, padx=5, sticky="ew")

        self.create_stat_card(
            summary,
            "Hata",
            "0",
            "Hata kaydi"
        ).grid(row=0, column=2, padx=5, sticky="ew")

        logs = self.create_card(
            self,
            "SISTEM OLAY GECMISI"
        )

        logs.pack(fill="both", expand=True)

        headers = [
            "Zaman",
            "Seviye",
            "Kaynak",
            "Olay Aciklamasi"
        ]

        table = ctk.CTkFrame(
            logs,
            fg_color="transparent"
        )

        table.pack(fill="x", padx=12, pady=10)

        widths = [150, 100, 150, 500]

        for column, header in enumerate(headers):

            table.grid_columnconfigure(column, weight=1)

            ctk.CTkLabel(
                table,
                text=header,
                font=("Arial", 12, "bold"),
                text_color=self.colors["cyan"],
                width=widths[column]
            ).grid(
                row=0,
                column=column,
                padx=5,
                pady=10,
                sticky="w"
            )

        ctk.CTkLabel(
            logs,
            text="Henuz sistem kaydi bulunmuyor.",
            text_color=self.colors["muted"],
            font=("Arial", 13)
        ).pack(expand=True, pady=60)

        ctk.CTkLabel(
            logs,
            text="Sistem olaylari entegrasyon asamasinda otomatik kaydedilecek.",
            text_color=self.colors["muted"],
            font=("Arial", 10)
        ).pack(pady=(0, 20))
