
import customtkinter as ctk

from Client.ui.base_page import BasePage


class CommunicationPage(BasePage):

    def __init__(self, parent, colors):
        super().__init__(parent, colors)

        self.create_communication_interface()

    def create_communication_interface(self):

        container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        container.pack(fill="both", expand=True)

        container.grid_columnconfigure(0, weight=3)
        container.grid_columnconfigure(1, weight=2)
        container.grid_rowconfigure(0, weight=1)

        compose = self.create_card(
            container,
            "MESAJ OLUSTURMA"
        )

        compose.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 10)
        )

        self.create_info_label(compose, "Gonderen istemci")

        ctk.CTkComboBox(
            compose,
            values=["CLIENT-01", "CLIENT-02"],
            width=250
        ).pack(anchor="w", padx=18, pady=5)

        self.create_info_label(compose, "Alici istemci")

        ctk.CTkComboBox(
            compose,
            values=["CLIENT-01", "CLIENT-02"],
            width=250
        ).pack(anchor="w", padx=18, pady=5)

        self.create_info_label(compose, "Haberlesme modu")

        ctk.CTkSegmentedButton(
            compose,
            values=["Guvenli", "Guvensiz"]
        ).pack(anchor="w", padx=18, pady=8)

        self.create_info_label(compose, "Mesaj turu")

        ctk.CTkSegmentedButton(
            compose,
            values=["Metin", "PDF Dosyasi"]
        ).pack(anchor="w", padx=18, pady=8)

        self.create_info_label(compose, "Mesaj icerigi")

        ctk.CTkTextbox(
            compose,
            height=170,
            fg_color=self.colors["background"],
            border_color=self.colors["border"],
            border_width=1
        ).pack(fill="x", padx=18, pady=8)

        ctk.CTkLabel(
            compose,
            text="PDF dosyasi secimi ve gonderim sonraki asamada eklenecek.",
            font=("Arial", 10),
            text_color=self.colors["muted"]
        ).pack(anchor="w", padx=18, pady=5)

        ctk.CTkButton(
            compose,
            text="GONDERIM ENTEGRASYONU SONRAKI ASAMADA",
            state="disabled",
            fg_color=self.colors["panel_light"]
        ).pack(fill="x", padx=18, pady=15)

        history = self.create_card(
            container,
            "HABERLESME GECMISI"
        )

        history.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(10, 0)
        )

        ctk.CTkLabel(
            history,
            text="Henuz haberlesme kaydi bulunmuyor.",
            text_color=self.colors["muted"],
            font=("Arial", 13)
        ).pack(expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            history,
            text="Mesaj ve dosya transferleri burada listelenecek.",
            text_color=self.colors["muted"],
            font=("Arial", 11)
        ).pack(pady=(0, 25))

