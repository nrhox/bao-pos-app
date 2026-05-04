from textual.screen import ModalScreen
from datetime import datetime
from textual.containers import Vertical, Center
from textual.widgets import Static, Button
from src.utils import currency
from src.constants import CONFIG


class ReceiptScreen(ModalScreen):
    def __init__(self, receipt_data: dict):
        super().__init__()
        self.data = receipt_data

    def compose(self):
        content = self.generate_receipt()

        with Center():
            with Vertical(id="receipt-container"):
                yield Static(content, id="receipt-text")
                yield Button("CLOSE (Esc)", variant="error", id="close-button")

    def generate_receipt(self):
        current_date = datetime.now()
        date = current_date.strftime("%d/%m/%Y")
        time = current_date.strftime("%H:%M:%S")

        width = 32
        l = []

        l.append(CONFIG["store_name"].center(width))
        l.append(CONFIG["address"].center(width))
        l.append("-" * width)
        l.append("TANGGAL : " + date)
        l.append("WAKTU   : " + time)
        l.append("KASIR   : " + CONFIG["casir_name"])

        l.append("-" * width)

        for _, item in self.data["items"].items():
            l.append(f"{item['name'][:width]}")
            qty_price = f"{item['qty']} x {currency(item['price'])}"
            subtotal = currency(item["qty"] * item["price"])
            spaces = width - len(qty_price) - len(subtotal)
            l.append(f"{qty_price}{' ' * spaces}{subtotal}")

        l.append("-" * width)
        l.append(f"SUB TOTAL:{currency(self.data['sub']).rjust(width-10)}")
        l.append(f"PPN (11%):{currency(self.data['vat']).rjust(width-10)}")
        discount_label = f"DISKON ({self.data['disc_lbl']}):"
        l.append(
            f"{discount_label}{currency(self.data['disc_total']).rjust(width - len(discount_label))}"
        )
        l.append(f"TOTAL:{currency(self.data['total']).rjust(width -6)}")
        l.append("-" * width)
        l.append(f"TUNAI:{currency(self.data['cash']).rjust(width - 6)}")
        l.append(f"KEMBALIAN:{currency(self.data['change']).rjust(width - 10)}")
        l.append("-" * width)
        l.append("TERIMA KASIH".center(width))
        l.append("SELAMAT BELANJA LAGI".center(width))
        l.append("Hub 081312345678".center(width))

        return "\n".join(l)

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "close-button":
            self.app.pop_screen()
