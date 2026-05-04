from textual.app import App
from textual.widgets import Header, Footer, DataTable, Static, Input, Button
from textual.containers import Vertical, Horizontal
from src.constants import CONFIG, PPN_RATE, PRODUCT_MAP
from src.utils import calculate_totals, currency
from src.receipt_screen import ReceiptScreen


class KasirApp(App):
    BINDINGS = [
        ("q", "quit", "Keluar"),
        ("ctrl+q", "quit", "Keluar"),
        ("+", "add_qty", "Tambah Item"),
        ("-", "remove_item", "Kurangi Item"),
        ("ctrl+s", "show_receipt", "Cetak struk"),
        ("ctrl+r", "reset_form"),
    ]

    CSS_PATH = "styled.tcss"

    def compose(self):
        yield Header(show_clock=True)
        with Horizontal():
            with Vertical(classes="card-product") as v:
                v.border_title = "Daftar Produk"
                yield DataTable(id="table-prod", cursor_type="row")
            with Vertical(classes="right-panel"):
                with Vertical(classes="card-cart") as v:
                    v.border_title = "Keranjang"
                    yield DataTable(id="table-cart", cursor_type="row")
                with Horizontal():
                    with Vertical(classes="container"):
                        with Vertical(classes="card-info") as v:
                            v.border_title = "INFO"
                            yield from self._create_info_rows()
                        with Vertical(classes="card-summary") as v:
                            v.border_title = "RANGKUMAN"
                            yield from self._create_summary_rows()
                    with Vertical(classes="container"):
                        with Vertical(classes="card-payment") as v:
                            v.border_title = "UANG TUNAI"
                            yield Input(placeholder="0", type="number", id="pay-input")
                        yield Button(
                            "Cetak Struk",
                            id="button-print",
                            variant="primary",
                            classes="button-action",
                        )
                        yield Button(
                            "RESET (^r)",
                            id="button-reset",
                            variant="error",
                            classes="button-action",
                        )
        yield Footer()

    def _create_info_rows(self):
        field = [
            ("SUB TOTAL:", "sub-total"),
            ("PPN:", "vat-pct"),
            ("DISKON:", "disc-pct"),
            ("TOTAL:", "total-price"),
        ]

        for label, id_name in field:
            with Horizontal(classes="info-bar"):
                yield Static(label, classes="label-info")
                yield Static("0", classes="value-info", id=id_name)

    def _create_summary_rows(self):
        field = [("TUNAI", "cash-val"), ("KEMBALIAN", "change-val")]
        for label, id_name in field:
            with Horizontal(classes="info-bar"):
                yield Static(label, classes="label-info")
                yield Static("0", classes="value-info", id=id_name)

    def on_mount(self):
        self.title = CONFIG["store_name"] + " " + CONFIG["app_name"]
        self.sub_title = CONFIG["casir_name"]

        self.cart = {}
        self.cash = 0

        tp = self.query_one("#table-prod", DataTable)
        tp.add_columns("Kode", "Nama Barang", "Harga")
        for code, (name, price) in PRODUCT_MAP.items():
            tp.add_row(code, name, currency(price))

        self.query_one("#table-cart", DataTable).add_columns(
            "Kode", "Nama", "Qty", "Harga", "Sub"
        )
        self.query_one("#vat-pct", Static).update(f"{PPN_RATE*100:.0f}%")
        self.query_one("#disc-pct", Static).update("0%")

    def refresh_cart(self):
        tc = self.query_one("#table-cart", DataTable)

        old_index = tc.cursor_row
        tc.clear()
        for pid, item in self.cart.items():
            tc.add_row(
                pid,
                item["name"],
                item["qty"],
                currency(item["price"]),
                currency(item["price"] * item["qty"]),
            )

        if old_index is not None:
            new_row_count = len(tc.rows)
            if new_row_count > 0:
                target_now = min(old_index, new_row_count - 1)
                tc.move_cursor(row=target_now)

        res = calculate_totals(self.cart, self.cash)

        self.query_one("#sub-total", Static).update(f"Rp {currency(res['sub_total'])}")
        self.query_one("#disc-pct", Static).update(res["disc_lbl"])
        self.query_one("#total-price", Static).update(
            f"Rp {currency(res['grand_total'])}"
        )
        self.query_one("#cash-val", Static).update(f"Rp {currency(self.cash)}")
        self.query_one("#change-val", Static).update(f"Rp {currency(res['change'])}")

    def add_to_cart(self, pid):
        if pid in self.cart:
            self.cart[pid]["qty"] += 1
        elif pid in PRODUCT_MAP:
            name, price = PRODUCT_MAP[pid]
            self.cart[pid] = {"name": name, "price": price, "qty": 1}

        self.refresh_cart()

    def on_data_table_row_selected(self, event: DataTable.RowSelected):
        if event.data_table.id == "table-prod":
            self.add_to_cart(event.data_table.get_row(event.row_key)[0])

    def action_add_qty(self):
        widget = self.focused

        if isinstance(widget, DataTable):
            coord = widget.cursor_coordinate

            if (
                widget.id == "table-prod" or widget.id == "table-cart"
            ) and widget.is_valid_coordinate(coord):
                row_key, _ = widget.coordinate_to_cell_key(coord)
                pid = widget.get_row(row_key)[0]

                self.add_to_cart(pid)

    def action_remove_item(self):
        widget = self.focused

        if isinstance(widget, DataTable):
            coord = widget.cursor_coordinate

            if (
                widget.id == "table-prod" or widget.id == "table-cart"
            ) and widget.is_valid_coordinate(coord):
                row_key, _ = widget.coordinate_to_cell_key(coord)
                pid = widget.get_row(row_key)[0]

                if pid in self.cart:
                    if self.cart[pid]["qty"] > 1:
                        self.cart[pid]["qty"] -= 1
                    else:
                        del self.cart[pid]

                    self.refresh_cart()
                    if not self.cart:
                        widget.focus()

    def on_input_submitted(self, event: Input.Submitted):
        if event.input.id == "pay-input":
            self.cash = int(event.value) if event.value.isdigit() else 0
            self.refresh_cart()

    def action_show_receipt(self):
        res = calculate_totals(self.cart, self.cash)

        receipt_data = {
            "items": self.cart,
            "sub": res["sub_total"],
            "vat": int(res["vat_amount"]),
            "total": res["grand_total"],
            "cash": self.cash,
            "change": res["change"],
            "disc_total": res["disc_total"],
            "disc_lbl": res["disc_lbl"],
        }

        if self.cart and res["change"] >= 0:
            self.push_screen(ReceiptScreen(receipt_data))
        elif res["change"] < 0:
            self.notify("Bayar dulu bro!!", severity="error")
        else:
            self.notify("Keranjang kosong", severity="warning")

    def action_reset_form(self):
        self.cash = 0
        self.cart = {}

        self.query_one("#pay-input", Input).clear()
        self.refresh_cart()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "button-print":
            self.action_show_receipt()

        elif event.button.id == "button-reset":
            self.action_reset_form()


if __name__ == "__main__":
    KasirApp().run()
