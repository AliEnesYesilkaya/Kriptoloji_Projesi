
import customtkinter as ctk

from Client.ui.header import Header
from Client.ui.sidebar import Sidebar

from Client.ui.pages.overview_page import OverviewPage
from Client.ui.pages.communication_page import CommunicationPage
from Client.ui.pages.cryptography_page import CryptographyPage
from Client.ui.pages.packet_monitor_page import PacketMonitorPage
from Client.ui.pages.performance_page import PerformancePage
from Client.ui.pages.system_logs_page import SystemLogsPage


class MainWindow(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Guvenli Haberlesme Sistemi")
        self.geometry("1440x900")
        self.minsize(1150, 750)

        self.colors = {
            "background": "#0B1220",
            "sidebar": "#111C2E",
            "panel": "#16243A",
            "panel_light": "#1D304A",
            "border": "#2A405D",
            "blue": "#2589E8",
            "cyan": "#20C5D8",
            "green": "#16C784",
            "red": "#F05252",
            "yellow": "#F5B942",
            "text": "#E7EEF8",
            "muted": "#91A4BD"
        }

        self.configure(
            fg_color=self.colors["background"]
        )

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = Header(self, self.colors)

        self.header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="nsew"
        )

        self.sidebar = Sidebar(
            self,
            self.colors,
            self.show_page
        )

        self.sidebar.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        self.content_area = ctk.CTkFrame(
            self,
            fg_color=self.colors["background"],
            corner_radius=0
        )

        self.content_area.grid(
            row=1,
            column=1,
            sticky="nsew",
            padx=20,
            pady=20
        )

        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(0, weight=1)

        self.current_page = None

        self.pages = {
            "Genel Bakis": OverviewPage,
            "Haberlesme": CommunicationPage,
            "Kriptografi": CryptographyPage,
            "Paket Izleme": PacketMonitorPage,
            "Performans": PerformancePage,
            "Sistem Kayitlari": SystemLogsPage
        }

        self.show_page("Genel Bakis")

    def show_page(self, page_name):

        if self.current_page is not None:
            self.current_page.destroy()

        page_class = self.pages[page_name]

        self.current_page = page_class(
            self.content_area,
            self.colors
        )

        self.current_page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.set_active_page(page_name)

        self.title(
            f"Guvenli Haberlesme Sistemi - {page_name}"
        )

