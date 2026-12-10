
import customtkinter as ctk


class ClientApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Güvenli Haberleşme - Client")
        self.geometry("1000x700")
        self.minsize(800, 600)

        self.create_widgets()

    def create_widgets(self):
        self.title_label = ctk.CTkLabel(
            self,
            text="Güvenli Haberleşme",
            font=("Arial", 24, "bold")
        )
        self.title_label.pack(pady=20)

        self.connection_frame = ctk.CTkFrame(self)
        self.connection_frame.pack(fill="x", padx=20, pady=10)

        self.ip_entry = ctk.CTkEntry(
            self.connection_frame,
            placeholder_text="Sunucu IP adresi"
        )
        self.ip_entry.pack(side="left", padx=10, pady=15)

        self.port_entry = ctk.CTkEntry(
            self.connection_frame,
            placeholder_text="Port"
        )
        self.port_entry.pack(side="left", padx=10, pady=15)

        self.connect_button = ctk.CTkButton(
            self.connection_frame,
            text="Bağlan"
        )
        self.connect_button.pack(side="left", padx=10)

        self.disconnect_button = ctk.CTkButton(
            self.connection_frame,
            text="Bağlantıyı Kes",
            state="disabled"
        )
        self.disconnect_button.pack(side="left", padx=10)

        self.status_label = ctk.CTkLabel(
            self,
            text="Bağlantı yok",
            text_color="red"
        )
        self.status_label.pack(pady=5)

        self.chat_area = ctk.CTkTextbox(
            self,
            height=350
        )
        self.chat_area.pack(fill="both", expand=True, padx=20, pady=10)

        self.message_entry = ctk.CTkEntry(
            self,
            placeholder_text="Mesajınızı yazın..."
        )
        self.message_entry.pack(fill="x", padx=20, pady=10)

        self.send_button = ctk.CTkButton(
            self,
            text="Gönder"
        )
        self.send_button.pack(pady=5)

