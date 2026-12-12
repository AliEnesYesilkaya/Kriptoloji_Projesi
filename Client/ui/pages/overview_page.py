
import tkinter as tk

from Client.ui.base_page import BasePage


class OverviewPage(BasePage):

    def __init__(self, parent, colors):
        super().__init__(parent, colors)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_overview()

    def create_overview(self):

        topology = self.create_card(self)

        topology.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=2,
            pady=2
        )

        canvas = tk.Canvas(
            topology,
            bg=self.colors["panel"],
            highlightthickness=0
        )

        canvas.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        canvas.bind(
            "<Configure>",
            lambda event: self.draw_topology(canvas, event)
        )

        stats = ctk_frame = self.create_stats_container()

        stats.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(15, 0)
        )

        self.create_stat_card(
            stats,
            "Aktif Istemci",
            "0 / 2",
            "Baglanti bekleniyor"
        ).grid(row=0, column=0, sticky="ew", padx=5)

        self.create_stat_card(
            stats,
            "Gonderilen Veri",
            "0 KB",
            "Henuz veri yok"
        ).grid(row=0, column=1, sticky="ew", padx=5)

        self.create_stat_card(
            stats,
            "Alinan Veri",
            "0 KB",
            "Henuz veri yok"
        ).grid(row=0, column=2, sticky="ew", padx=5)

    def create_stats_container(self):

        import customtkinter as ctk

        stats = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        for column in range(3):
            stats.grid_columnconfigure(column, weight=1)

        return stats

    def draw_topology(self, canvas, event):

        canvas.delete("all")

        width = event.width
        height = event.height

        center_y = height * 0.48

        positions = [
            width * 0.18,
            width * 0.50,
            width * 0.82
        ]

        canvas.create_line(
            positions[0] + 75,
            center_y,
            positions[1] - 85,
            center_y,
            fill=self.colors["cyan"],
            width=3,
            arrow=tk.BOTH
        )

        canvas.create_line(
            positions[1] + 85,
            center_y,
            positions[2] - 75,
            center_y,
            fill=self.colors["cyan"],
            width=3,
            arrow=tk.BOTH
        )

        devices = [
            ("CLIENT-01", "Istemci 1", positions[0], 150, 100),
            ("SERVER", "TCP Haberlesme Sunucusu", positions[1], 175, 115),
            ("CLIENT-02", "Istemci 2", positions[2], 150, 100)
        ]

        for name, description, x, w, h in devices:

            server = name == "SERVER"

            fill = (
                "#203F5D" if server
                else self.colors["panel_light"]
            )

            outline = (
                self.colors["blue"] if server
                else self.colors["border"]
            )

            canvas.create_rectangle(
                x - w / 2,
                center_y - h / 2,
                x + w / 2,
                center_y + h / 2,
                fill=fill,
                outline=outline,
                width=2
            )

            canvas.create_text(
                x,
                center_y - 20,
                text=name,
                fill=self.colors["text"],
                font=("Arial", 15, "bold")
            )

            canvas.create_text(
                x,
                center_y + 7,
                text=description,
                fill=self.colors["muted"],
                font=("Arial", 10)
            )

            canvas.create_text(
                x,
                center_y + 30,
                text="● Baglanti bekleniyor",
                fill=self.colors["yellow"],
                font=("Arial", 9)
            )

        canvas.create_text(
            width / 2,
            height - 45,
            text="Tum istemci haberlesmeleri merkezi sunucu uzerinden gerceklesir.",
            fill=self.colors["muted"],
            font=("Arial", 12)
        )

