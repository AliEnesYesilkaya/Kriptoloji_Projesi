
import customtkinter as ctk

from Client.ui.base_page import BasePage


class CryptographyPage(BasePage):

    def __init__(self, parent, colors):
        super().__init__(parent, colors)

        self.create_cryptography_interface()

    def create_cryptography_interface(self):

        self.create_section_label(
            self,
            "SIMETRIK SIFRELEME"
        )

        aes = self.create_card(self)

        aes.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            aes,
            text="AES-128",
            font=("Arial", 22, "bold"),
            text_color=self.colors["cyan"]
        ).pack(anchor="w", padx=18, pady=(15, 5))

        ctk.CTkLabel(
            aes,
            text="Veri aktariminda kullanilacak simetrik sifreleme algoritmasi.",
            text_color=self.colors["muted"]
        ).pack(anchor="w", padx=18, pady=5)

        aes_options = ctk.CTkFrame(
            aes,
            fg_color="transparent"
        )

        aes_options.pack(fill="x", padx=18, pady=12)

        ctk.CTkLabel(
            aes_options,
            text="Anahtar uzunlugu: 128 bit",
            text_color=self.colors["text"]
        ).pack(side="left", padx=(0, 30))

        ctk.CTkLabel(
            aes_options,
            text="Mod: GCM / CBC karsilastirmasi",
            text_color=self.colors["text"]
        ).pack(side="left")

        self.create_section_label(
            self,
            "ANAHTAR DEGISTIRME YONTEMLERI"
        )

        grid = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        grid.pack(fill="both", expand=True)

        for column in range(2):
            grid.grid_columnconfigure(column, weight=1)

        algorithms = [
            ("RSA-2048", "Asimetrik sifreleme ile anahtar aktarimi"),
            ("DH-2048", "Diffie-Hellman anahtar degisimi"),
            ("ECDH", "Eliptik egri tabanli anahtar degisimi"),
            ("ML-KEM-768", "Kuantum sonrasi anahtar kapsulleme")
        ]

        for index, (name, description) in enumerate(algorithms):

            row = index // 2
            column = index % 2

            card = self.create_card(grid)

            card.grid(
                row=row,
                column=column,
                sticky="nsew",
                padx=6,
                pady=6
            )

            ctk.CTkLabel(
                card,
                text=name,
                font=("Arial", 19, "bold"),
                text_color=self.colors["cyan"]
            ).pack(anchor="w", padx=16, pady=(15, 8))

            ctk.CTkLabel(
                card,
                text=description,
                font=("Arial", 11),
                text_color=self.colors["muted"]
            ).pack(anchor="w", padx=16, pady=5)

            ctk.CTkLabel(
                card,
                text="Durum: Entegrasyon bekleniyor",
                font=("Arial", 11, "bold"),
                text_color=self.colors["yellow"]
            ).pack(anchor="w", padx=16, pady=(8, 15))

