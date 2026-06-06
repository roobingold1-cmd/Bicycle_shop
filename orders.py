from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

from sqlalchemy import delete, func, insert, select, update

from db_connection import (
    engine,
    get_all,
    get_one,
    order_items,
    order_statuses,
    orders,
    pickup_points,
    products,
    users,
)
from products import ACCENT_BG, FONT_FAMILY, PRIMARY_BG, SECONDARY_BG, by_id, id_by_name, parse_int, required, \
    set_window_icon

# Добавляем цвет для hover
HOVER_BG = "#9370DB"

DATE_FORMAT = "%Y-%m-%d"


def parse_date(value, label):
    value = required(value, label)
    try:
        return datetime.strptime(value, DATE_FORMAT).date()
    except ValueError as err:
        raise ValueError(f"Поле «{label}» должно быть датой в формате ГГГГ-ММ-ДД.") from err


def product_stock(data, product_id):
    for row in data:
        if row["id"] == product_id:
            return row["stock_quantity"]
    return 0


def product_name(data, product_id):
    for row in data:
        if row["id"] == product_id:
            return row["name"]
    return "товар"


class OrderList:
    def __init__(self, parent, editable, user_name):
        self.admin = editable
        self.user_name = user_name
        self.data = []
        self.orders = []
        self.selected_id = None
        self.card_by_id = {}

        self.win = tk.Toplevel(parent)
        self.win.title("Заказы")
        self.win.geometry("1100x560")
        self.win.configure(bg=PRIMARY_BG)
        set_window_icon(self.win)

        tk.Label(self.win, text=self.user_name, bg=PRIMARY_BG,
                 font=(FONT_FAMILY, 10)).pack(anchor="ne", padx=10, pady=(8, 0))
        tk.Label(self.win, text="Список заказов", bg=SECONDARY_BG, fg="white",
                 font=(FONT_FAMILY, 14, "bold")).pack(fill="x", padx=8, pady=(0, 8))

        panel = tk.Frame(self.win, bg=PRIMARY_BG)
        panel.pack(fill="x", padx=8, pady=8)

        if editable:
            tk.Button(panel, text="Добавить", command=self.add).pack(side="left", padx=4)
            tk.Button(panel, text="Изменить", command=self.edit).pack(side="left", padx=4)
            tk.Button(panel, text="Удалить", command=self.delete).pack(side="left", padx=4)

        tk.Button(panel, text="Назад", command=self.win.destroy).pack(side="right")

        self.canvas = tk.Canvas(self.win, bg=PRIMARY_BG, highlightthickness=0)
        self.scroll = tk.Scrollbar(self.win, orient="vertical", command=self.canvas.yview)
        self.cards = tk.Frame(self.canvas, bg=PRIMARY_BG)
        self.cards.bind("<Configure>", lambda _event: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.cards, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scroll.set)
        self.canvas.pack(side="left", expand=True, fill="both", padx=(8, 0), pady=8)
        self.scroll.pack(side="right", fill="y", pady=8)
        self.load()

    def load(self):
        query = (
            select(
                orders,
                order_items.c.product_id,
                order_items.c.quantity,
                products.c.article,
                products.c.name.label("product"),
                order_statuses.c.name.label("status"),
                pickup_points.c.address,
                users.c.full_name.label("full_name"),
            )
            .join(order_statuses, order_statuses.c.status_id == orders.c.status_id)
            .join(pickup_points, pickup_points.c.pickup_point_id == orders.c.pickup_point_id)
            .outerjoin(users, users.c.user_id == orders.c.user_id)
            .join(order_items, order_items.c.order_id == orders.c.order_id)
            .join(products, products.c.product_id == order_items.c.product_id)
            .order_by(orders.c.order_id)
        )
        try:
            self.data = list(get_all(query))
        except Exception as err:
            messagebox.showerror("Ошибка БД", f"Не удалось загрузить заказы:\n{err}", parent=self.win)
            return

        orders_by_id = {}
        for row in self.data:
            if row["order_id"] not in orders_by_id:
                orders_by_id[row["order_id"]] = dict(row)
                orders_by_id[row["order_id"]]["articles"] = []
            orders_by_id[row["order_id"]]["articles"].append(row["article"])
        self.orders = list(orders_by_id.values())
        self.show()

    def show(self):
        for child in self.cards.winfo_children():
            child.destroy()
        self.card_by_id = {}
        self.selected_id = None

        for row in self.orders:
            row["order_articles"] = ", ".join(row["articles"])
            self.card(row)

    def card(self, row):
        # Внешняя рамка
        outer = tk.Frame(self.cards, bg="black", padx=2, pady=2)
        outer.pack(fill="x", padx=8, pady=5)
        self.card_by_id[row["order_id"]] = outer

        # Внутренняя карточка
        inner = tk.Frame(outer, bg=PRIMARY_BG)
        inner.pack(fill="x")

        # Блок с текстом
        text_box = tk.Frame(inner, bg=PRIMARY_BG, highlightbackground="black", highlightthickness=2)
        text_box.pack(side="left", expand=True, fill="both", padx=8, pady=8)

        lines = [
            (f"Артикул заказа: {row['order_articles']}", (FONT_FAMILY, 11, "bold")),
            (f"Статус заказа: {row['status']}", (FONT_FAMILY, 10)),
            (f"Адрес пункта выдачи: {row['address']}", (FONT_FAMILY, 10)),
            (f"Дата заказа: {row['order_date']}", (FONT_FAMILY, 10)),
        ]
        for text, font in lines:
            tk.Label(text_box, text=text, bg=PRIMARY_BG, font=font, anchor="w").pack(fill="x", padx=8, pady=2)

        # Блок с датой доставки
        date_box = tk.Frame(inner, bg=PRIMARY_BG, width=170, highlightbackground="black", highlightthickness=2)
        date_box.pack(side="right", fill="both", padx=(0, 8), pady=8)
        date_box.pack_propagate(False)
        tk.Label(date_box, text=f"Дата доставки\n\n{row['delivery_date']}",
                 bg=PRIMARY_BG, justify="center").pack(expand=True)

        # Функции для hover-эффекта
        def on_hover_start(event):
            if self.selected_id != row["order_id"]:
                outer.config(bg=ACCENT_BG)
                inner.config(bg=HOVER_BG)
                for child in inner.winfo_children():
                    try:
                        child.config(bg=HOVER_BG)
                        for subchild in child.winfo_children():
                            try:
                                subchild.config(bg=HOVER_BG)
                            except:
                                pass
                    except:
                        pass

        def on_hover_end(event):
            if self.selected_id != row["order_id"]:
                outer.config(bg="black")
                inner.config(bg=PRIMARY_BG)
                for child in inner.winfo_children():
                    try:
                        child.config(bg=PRIMARY_BG)
                        for subchild in child.winfo_children():
                            try:
                                subchild.config(bg=PRIMARY_BG)
                            except:
                                pass
                    except:
                        pass

        # Привязываем события ко всем элементам карточки
        for widget in (outer, inner, text_box, date_box,
                       *text_box.winfo_children(), *date_box.winfo_children()):
            widget.bind("<Button-1>", lambda _event, order_id=row["order_id"]: self.select(order_id))
            widget.bind("<Double-1>", lambda _event: self.edit() if self.admin else None)
            widget.bind("<Enter>", on_hover_start)
            widget.bind("<Leave>", on_hover_end)

    def select(self, order_id):
        self.selected_id = order_id
        for card in self.cards.winfo_children():
            card.config(bg="black")
        self.card_by_id[order_id].config(bg=ACCENT_BG)

    def selected(self):
        if not self.selected_id:
            messagebox.showerror("Ошибка", "Выберите заказ.", parent=self.win)
            return None
        return next(row for row in self.data if row["order_id"] == self.selected_id)

    def add(self):
        OrderForm(self.win, self)

    def edit(self):
        row = self.selected()
        if row:
            OrderForm(self.win, self, row)

    def delete(self):
        row = self.selected()
        if not row or not messagebox.askyesno("Удаление", f"Удалить заказ {row['order_id']}?", parent=self.win):
            return
        try:
            with engine.begin() as connection:
                connection.execute(delete(order_items).where(order_items.c.order_id == row["order_id"]))
                connection.execute(delete(orders).where(orders.c.order_id == row["order_id"]))
            self.load()
        except Exception as err:
            messagebox.showerror("Ошибка БД", f"Не удалось удалить заказ:\n{err}", parent=self.win)


class OrderForm:
    def __init__(self, parent, owner, row=None):
        self.owner = owner
        self.row = dict(row) if row else None
        self.item_rows = []
        self.lookups = {
            "status_id": list(get_all(
                select(order_statuses.c.status_id.label("id"), order_statuses.c.name).order_by(order_statuses.c.name))),
            "pickup_point_id": list(
                get_all(
                    select(pickup_points.c.pickup_point_id.label("id"), pickup_points.c.address.label("name")).order_by(
                        pickup_points.c.address))
            ),
            "user_id": list(get_all(
                select(users.c.user_id.label("id"), users.c.full_name.label("name")).order_by(users.c.full_name))),
            "product_id": list(
                get_all(
                    select(
                        products.c.product_id.label("id"),
                        products.c.stock_quantity,
                        func.concat(products.c.article, " - ", products.c.name).label("name"),
                    ).order_by(products.c.article)
                )
            ),
        }
        self.win = tk.Toplevel(parent)
        self.win.title("Заказ")
        self.win.configure(bg=PRIMARY_BG)
        set_window_icon(self.win)
        self.fields = {}
        self.build()

    def build(self):
        title = "Редактирование заказа" if self.row else "Добавление заказа"
        tk.Label(self.win, text=title, bg=SECONDARY_BG, fg="white",
                 font=(FONT_FAMILY, 14, "bold")).pack(fill="x", padx=10, pady=(10, 0))

        form = tk.Frame(self.win, bg=PRIMARY_BG)
        form.pack(padx=10, pady=10)

        specs = [
            ("receipt_code", "Код выдачи", "entry"),
            ("status_id", "Статус", "combo"),
            ("pickup_point_id", "Пункт выдачи", "combo"),
            ("user_id", "Клиент", "combo"),
            ("order_date", "Дата заказа", "entry"),
            ("delivery_date", "Дата выдачи", "entry"),
        ]
        if self.row:
            specs.insert(0, ("order_id", "Номер", "entry"))

        for index, (key, label, kind) in enumerate(specs):
            tk.Label(form, text=label, bg=PRIMARY_BG).grid(row=index, column=0, sticky="w", pady=3)
            if kind == "combo":
                widget = ttk.Combobox(form, values=[item["name"] for item in self.lookups[key]],
                                      state="readonly", width=35)
                if self.row and self.row.get(key) is not None:
                    widget.set(by_id(self.lookups[key], self.row[key]))
                elif self.lookups[key]:
                    widget.current(0)
            else:
                widget = tk.Entry(form, width=38)
                if self.row:
                    value = self.row.get(key)
                    widget.insert(0, "" if value is None else value)
                    if key == "order_id":
                        widget.config(state="readonly")
            widget.grid(row=index, column=1, pady=3)
            self.fields[key] = widget

        tk.Label(self.win, text="Товары заказа", bg=PRIMARY_BG,
                 font=(FONT_FAMILY, 10, "bold")).pack(anchor="w", padx=10)

        self.items_frame = tk.Frame(self.win, bg=PRIMARY_BG)
        self.items_frame.pack(fill="x", padx=10)

        tk.Button(self.win, text="Добавить товар", command=self.add_item_row).pack(anchor="w", padx=10, pady=4)

        if self.row:
            query = (
                select(order_items.c.product_id, order_items.c.quantity)
                .where(order_items.c.order_id == self.row["order_id"])
                .order_by(order_items.c.product_id)
            )
            for item in get_all(query):
                self.add_item_row(item["product_id"], item["quantity"])
        else:
            self.add_item_row()

        tk.Button(self.win, text="Сохранить", command=self.save,
                  bg=ACCENT_BG, fg="white", activeforeground="white").pack(side="left", padx=10, pady=10)
        tk.Button(self.win, text="Отмена", command=self.win.destroy).pack(side="left", padx=10, pady=10)

    def add_item_row(self, product_id=None, quantity=1):
        line = tk.Frame(self.items_frame)
        line.pack(fill="x", pady=2)
        product = ttk.Combobox(line, values=[item["name"] for item in self.lookups["product_id"]],
                               state="readonly", width=35)
        product.pack(side="left", padx=(0, 5))
        if product_id:
            product.set(by_id(self.lookups["product_id"], product_id))
        elif self.lookups["product_id"]:
            product.current(0)
        quantity_entry = tk.Entry(line, width=8)
        quantity_entry.insert(0, quantity)
        quantity_entry.pack(side="left", padx=5)
        tk.Button(line, text="Удалить", command=lambda: self.remove_item_row(line)).pack(side="left", padx=5)
        self.item_rows.append((line, product, quantity_entry))

    def remove_item_row(self, line):
        self.item_rows = [row for row in self.item_rows if row[0] != line]
        line.destroy()

    def save(self):
        try:
            receipt_code = required(self.fields["receipt_code"].get(), "Код выдачи")
            order_date = parse_date(self.fields["order_date"].get(), "Дата заказа")
            delivery_date = parse_date(self.fields["delivery_date"].get(), "Дата выдачи")

            if delivery_date < order_date:
                raise ValueError("Дата выдачи не может быть раньше даты заказа.")

            duplicate_query = select(func.count().label("count")).select_from(orders).where(
                orders.c.receipt_code == receipt_code)
            if self.row:
                duplicate_query = duplicate_query.where(orders.c.order_id != self.row["order_id"])
            if get_one(duplicate_query)["count"]:
                raise ValueError("Заказ с таким кодом выдачи уже существует.")

            order_data = {
                "receipt_code": receipt_code,
                "order_date": order_date,
                "delivery_date": delivery_date,
                "pickup_point_id": id_by_name(self.lookups["pickup_point_id"], self.fields["pickup_point_id"].get()),
                "user_id": id_by_name(self.lookups["user_id"], self.fields["user_id"].get()),
                "status_id": id_by_name(self.lookups["status_id"], self.fields["status_id"].get()),
            }

            items = []
            product_ids = set()
            for _line, product, quantity_entry in self.item_rows:
                product_id = id_by_name(self.lookups["product_id"], product.get())
                if product_id in product_ids:
                    raise ValueError("Один товар нельзя добавить в заказ несколько раз.")
                product_ids.add(product_id)
                quantity = parse_int(quantity_entry.get(), "Количество товара", min_value=1)
                stock_quantity = product_stock(self.lookups["product_id"], product_id)
                if quantity > stock_quantity:
                    name = product_name(self.lookups["product_id"], product_id)
                    raise ValueError(
                        f"Нельзя добавить «{name}» в количестве {quantity}. На складе доступно: {stock_quantity}.")
                items.append({"product_id": product_id, "quantity": quantity})

            if not items:
                raise ValueError("Добавьте хотя бы один товар в заказ.")

            with engine.begin() as connection:
                if self.row:
                    connection.execute(
                        update(orders).where(orders.c.order_id == self.row["order_id"]).values(**order_data))
                    order_id = self.row["order_id"]
                    connection.execute(delete(order_items).where(order_items.c.order_id == order_id))
                else:
                    order_id = connection.execute(
                        insert(orders).values(**order_data).returning(orders.c.order_id)).scalar_one()
                for item in items:
                    connection.execute(insert(order_items).values(order_id=order_id, **item))

            self.win.destroy()
            self.owner.load()
        except Exception as err:
            messagebox.showerror("Ошибка", str(err), parent=self.win)