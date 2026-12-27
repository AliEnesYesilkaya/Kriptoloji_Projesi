import customtkinter as ctk

from Client.ui.base_page import BasePage


class PacketMonitorPage(BasePage):

    def __init__(self, parent, colors):
        super().__init__(parent, colors)

        self.root = self.winfo_toplevel()

        self.filter_source = ctk.StringVar(
            value="Tüm kaynaklar"
        )

        self.filter_type = ctk.StringVar(
            value="Tüm türler"
        )

        self._build()
        self.refresh()

    def _build(self):

        filters = self.create_card(
            self,
            "PAKET FİLTRELEME"
        )

        filters.pack(
            fill="x",
            pady=(0, 12)
        )

        row = ctk.CTkFrame(
            filters,
            fg_color="transparent"
        )

        row.pack(
            fill="x",
            padx=12,
            pady=10
        )

        ctk.CTkComboBox(
            row,
            values=[
                "Tüm kaynaklar",
                "CLIENT-01",
                "CLIENT-02",
                "SERVER"
            ],
            variable=self.filter_source,
            command=lambda _: self.refresh(),
            width=180
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkComboBox(
            row,
            values=[
                "Tüm türler",
                "TEXT",
                "PDF_START",
                "PDF_CHUNK",
                "PDF_END",
                "HANDSHAKE",
                "ACK",
                "ERROR"
            ],
            variable=self.filter_type,
            command=lambda _: self.refresh(),
            width=190
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            row,
            text="YENİLE",
            command=self.refresh,
            width=100
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            row,
            text="LİSTEYİ TEMİZLE",
            command=self.clear_display,
            width=130,
            fg_color=self.colors["red"]
        ).pack(
            side="right",
            padx=5
        )

        table_card = self.create_card(
            self,
            "CANLI PAKET KAYITLARI"
        )

        table_card.pack(
            fill="both",
            expand=True
        )

        self.table = ctk.CTkTextbox(
            table_card,
            wrap="none"
        )

        self.table.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        self.table.insert(
            "end",
            "No   Zaman                 Kaynak       Hedef        Paket türü       Mod       Boyut\n"
        )

        self.table.insert(
            "end",
            "-" * 100 + "\n"
        )

        self.after(
            1000,
            self._poll
        )

    def _events(self):

        return list(
            getattr(
                self.root,
                "packet_events",
                []
            ) or []
        )

    def refresh(self):

        if not self.winfo_exists():
            return

        events = self._events()

        source = self.filter_source.get()
        packet_type = self.filter_type.get()

        self.table.delete(
            "1.0",
            "end"
        )

        self.table.insert(
            "end",
            "No   Zaman                 Kaynak       Hedef        Paket türü       Mod       Boyut\n"
        )

        self.table.insert(
            "end",
            "-" * 100 + "\n"
        )

        shown = 0

        for i, item in enumerate(events, 1):

            if isinstance(item, dict):

                src = str(
                    item.get(
                        "source",
                        item.get("sender_id", "-")
                    )
                )

                dst = str(
                    item.get(
                        "target",
                        item.get("target_id", "-")
                    )
                )

                packet = str(
                    item.get(
                        "type",
                        item.get("packet_type", "UNKNOWN")
                    )
                )

                mode = str(
                    item.get("mode", "-")
                )

                size = item.get(
                    "bytes",
                    item.get("wire_bytes", 0)
                )

                stamp = str(
                    item.get(
                        "time",
                        item.get("timestamp", "")
                    )
                )

            else:
                src = "-"
                dst = "-"
                packet = str(item)
                mode = "-"
                size = 0
                stamp = ""

            if source != "Tüm kaynaklar" and src != source:
                continue

            if packet_type != "Tüm türler" and packet_type not in packet:
                continue

            self.table.insert(
                "end",
                f"{i:<4} {stamp:<21} {src:<12} "
                f"{dst:<12} {packet:<15} {mode:<9} {size}\n"
            )

            shown += 1

        if shown == 0:

            self.table.insert(
                "end",
                "Henüz paket kaydı yok. Haberleşme sayfasından bağlantı/mesaj/PDF testi yapın.\n"
            )

    def clear_display(self):

        events = getattr(
            self.root,
            "packet_events",
            None
        )

        if isinstance(events, list):
            events.clear()

        self.refresh()

    def _poll(self):

        if not self.winfo_exists():
            return

        self.refresh()

        self.after(
            1200,
            self._poll
        )