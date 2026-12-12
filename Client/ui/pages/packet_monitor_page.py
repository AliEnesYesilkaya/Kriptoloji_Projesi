
import customtkinter as ctk

from Client.ui.base_page import BasePage


class PacketMonitorPage(BasePage):

    def __init__(self, parent, colors):
        super().__init__(parent, colors)

        self.create_packet_interface()

    def create_packet_interface(self):

        filters = self.create_card(
            self,
            "PAKET FILTRELEME"
        )

        filters.pack(fill="x", pady=(0, 15))

        filter_row = ctk.CTkFrame(
            filters,
            fg_color="transparent"
        )

        filter_row.pack(fill="x", padx=15, pady=10)

        ctk.CTkComboBox(
            filter_row,
            values=["Tum paketler", "CLIENT-01", "CLIENT-02", "SERVER"],
            width=180
        ).pack(side="left", padx=5)

        ctk.CTkComboBox(
            filter_row,
            values=["Tum turler", "Metin", "PDF", "Anahtar degisimi"],
            width=180
        ).pack(side="left", padx=5)

        ctk.CTkComboBox(
            filter_row,
            values=["Tum modlar", "Guvenli", "Guvensiz"],
            width=150
        ).pack(side="left", padx=5)

        table_card = self.create_card(
            self,
            "PAKET LISTESI"
        )

        table_card.pack(fill="both", expand=True)

        headers = [
            "Paket No",
            "Kaynak",
            "Hedef",
            "Tur",
            "Boyut",
            "Sifreleme",
            "Durum"
        ]

        table = ctk.CTkFrame(
            table_card,
            fg_color="transparent"
        )

        table.pack(fill="x", padx=10, pady=10)

        for column, header in enumerate(headers):

            table.grid_columnconfigure(column, weight=1)

            ctk.CTkLabel(
                table,
                text=header,
                font=("Arial", 11, "bold"),
                text_color=self.colors["cyan"]
            ).grid(
                row=0,
                column=column,
                padx=5,
                pady=10,
                sticky="ew"
            )

        ctk.CTkLabel(
            table_card,
            text="Henuz paket kaydi bulunmuyor.",
            text_color=self.colors["muted"],
            font=("Arial", 13)
        ).pack(expand=True, pady=70)

        ctk.CTkLabel(
            table_card,
            text="Gercek paket verileri ag entegrasyonundan sonra gosterilecek.",
            text_color=self.colors["muted"],
            font=("Arial", 10)
        ).pack(pady=(0, 20))

