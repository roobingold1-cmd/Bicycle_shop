from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from sqlalchemy import delete, func, insert, select, update

from db_connection import (
    categories,
    engine,
    get_all,
    get_one,
    manufacturers,
    order_items,
    products,
    suppliers,
)

APP_DIR = Path(__file__).resolve().parent
IMG_DIR = APP_DIR / "import"

PRIMARY_BG = "#FFFFFF"
SECONDARY_BG = "#6A5ACD"
ACCENT_BG = "#4B0082"
DISCOUNT_BG = "#483D8B"
OUT_OF_STOCK_BG = "#D9D9D9"
HOVER_BG = "#9370DB"  # Цвет при наведении (светло-фиолетовый)
FONT_FAMILY = "Arial"

ADMIN_ROLE_ID = 1
MANAGER_ROLE_ID = 2


def money(value):
    return f"{float(value):,.2f}".replace(",", " ") + " руб."


def required(value, label):
    value = value.strip()
    if not value:
        raise ValueError(f"Заполните поле «{label}».")
    return value


def parse_int(value, label, min_value=None, max_value=None):
    try:
        number = int(required(value, label))
    except ValueError as err:
        if "Заполните" in str(err):
            raise
        raise ValueError(f"Поле «{label}» должно быть целым числом.") from err
    if min_value is not None and number < min_value:
        raise ValueError(f"Поле «{label}» не может быть меньше {min_value}.")
    if max_value is not None and number > max_value:
        raise ValueError(f"Поле «{label}» не может быть больше {max_value}.")
    return number


def parse_float(value, label, min_value=None):
    try:
        number = float(required(value, label).replace(",", "."))
    except ValueError as err:
        if "Заполните" in str(err):
            raise
        raise ValueError(f"Поле «{label}» должно быть числом.") from err
    if min_value is not None and number < min_value:
        raise ValueError(f"Поле «{label}» не может быть меньше {min_value}.")
    return number


def by_id(rows, row_id):
    for row in rows:
        if row["id"] == row_id:
            return row["name"]
    return ""


def id_by_name(rows, name):
    for row in rows:
        if row["name"] == name:
            return row["id"]
    raise ValueError("Выберите значение из списка.")


def product_photo_path(image_path):
    path = IMG_DIR / (image_path or "picture.png")
    if path.exists():
        if path.suffix.lower() == ".png":
            return path
        png_path = path.with_suffix(".png")
        if png_path.exists():
            return png_path
    return IMG_DIR / "picture.png"


def load_photo(path):
    try:
        return tk.PhotoImage(file=str(path))
    except tk.TclError:
        return None


def set_window_icon(window):
    try:
        window.iconbitmap(str(IMG_DIR / "icon.ico"))
    except tk.TclError:
        icon = load_photo(IMG_DIR / "icon.png")
        if icon:
            window.iconphoto(True, icon)
            window.app_icon = icon


def photo_fits(photo, width, height):
    return photo.width() <= width and photo.height() <= height


def fit_photo(photo, width, height):
    if photo_fits(photo, width, height):
        return photo
    factor = max(
        (photo.width() + width - 1) // width,
        (photo.height() + height - 1) // height,
    )
    return photo.subsample(factor, factor)


class ProductList:
    def __init__(self, root, admin, filters, user_name):
        self.root = root
        self.admin = admin
        self.filters = filters
        self.user_name = user_name
        self.data = []
        self.photos = []
        self.selected_id = None
        self.card_by_id = {}

        self.search = tk.StringVar()
        self.discount = tk.StringVar(value="Все диапазоны")
        self.sorting = tk.StringVar(value="Количество")
        self.direction = tk.StringVar(value="По возрастанию")

        self.win = tk.Toplevel(root)
        self.win.title("Товары")
        self.win.geometry("1150x680")
        self.win.configure(bg=PRIMARY_BG)
        set_window_icon(self.win)

        self.frame = tk.Frame(self.win, bg=PRIMARY_BG)
        self.frame.pack(expand=True, fill="both")
        self.build()
        self.load()

    def filters_allowed(self):
        return self.filters

    def admin_allowed(self):
        return self.admin

    def build(self):
        header = tk.Frame(self.frame, bg=PRIMARY_BG)
        header.pack(fill="x", padx=20, pady=14)

        tk.Label(
            header,
            text="Список товаров",
            bg=PRIMARY_BG,
            fg=ACCENT_BG,
            font=(FONT_FAMILY, 18, "bold"),
        ).pack(side="left")
        tk.Label(
            header,
            text=self.user_name,
            bg=PRIMARY_BG,
            font=(FONT_FAMILY, 10, "bold"),
        ).pack(side="right", padx=(12, 0))
        tk.Button(header, text="Назад", command=self.win.destroy, fg=ACCENT_BG, bg=PRIMARY_BG).pack(side="right")

        panel = tk.Frame(self.frame, bg=PRIMARY_BG)
        panel.pack(fill="x", padx=20, pady=(0, 10))

        if self.filters_allowed():
            tk.Label(panel, text="Поиск", bg=PRIMARY_BG).pack(side="left", padx=(0, 4))
            tk.Entry(panel, textvariable=self.search, width=28).pack(side="left", padx=(0, 8))
            tk.Label(panel, text="Фильтр скидки", bg=PRIMARY_BG).pack(side="left", padx=(0, 4))
            ttk.Combobox(
                panel,
                textvariable=self.discount,
                values=["Все диапазоны", "0-11%", "12-18%", "19% и более"],
                state="readonly",
                width=16,
            ).pack(side="left", padx=(0, 8))
            tk.Label(panel, text="Сортировать по", bg=PRIMARY_BG).pack(side="left", padx=(0, 4))
            ttk.Combobox(
                panel,
                textvariable=self.sorting,
                values=["Количество", "Цена", "Скидка"],
                state="readonly",
                width=16,
            ).pack(side="left", padx=(0, 8))
            tk.Label(panel, text="Порядок", bg=PRIMARY_BG).pack(side="left", padx=(0, 4))
            ttk.Combobox(
                panel,
                textvariable=self.direction,
                values=["По возрастанию", "По убыванию"],
                state="readonly",
                width=18,
            ).pack(side="left", padx=(0, 8))

            self.search.trace_add("write", lambda *_args: self.show())
            self.discount.trace_add("write", lambda *_args: self.show())
            self.sorting.trace_add("write", lambda *_args: self.show())
            self.direction.trace_add("write", lambda *_args: self.show())

        if self.admin_allowed():
            tk.Button(panel, text="Добавить", command=self.add).pack(side="left", padx=4)
            tk.Button(panel, text="Изменить", command=self.edit).pack(side="left", padx=4)
            tk.Button(panel, text="Удалить", command=self.delete).pack(side="left", padx=4)

        self.canvas = tk.Canvas(self.frame, bg=PRIMARY_BG, highlightthickness=0)
        self.scroll = tk.Scrollbar(self.frame, orient="vertical", command=self.canvas.yview)
        self.cards = tk.Frame(self.canvas, bg=PRIMARY_BG)
        self.cards.bind("<Configure>", lambda _event: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.cards, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scroll.set)
        self.canvas.pack(side="left", expand=True, fill="both", padx=(20, 0), pady=(0, 20))
        self.scroll.pack(side="right", fill="y", padx=(0, 20), pady=(0, 20))

    def load(self):
        query = (
            select(
                products,
                suppliers.c.name.label("supplier_name"),
                manufacturers.c.name.label("manufacturer_name"),
                categories.c.name.label("category_name"),
            )
            .join(suppliers, suppliers.c.supplier_id == products.c.supplier_id)
            .join(manufacturers, manufacturers.c.manufacturer_id == products.c.manufacturer_id)
            .join(categories, categories.c.category_id == products.c.category_id)
            .order_by(products.c.product_id)
        )
        try:
            self.data = list(get_all(query))
        except Exception as err:
            messagebox.showerror("Ошибка БД", f"Не удалось загрузить товары:\n{err}")
            return
        self.show()

    def show(self):
        data = self.data[:]
        if self.filters_allowed():
            text = self.search.get().lower().strip()
            if text:
                data = [
                    row
                    for row in data
                    if text
                       in " ".join(
                        str(row[key] or "")
                        for key in (
                            "article",
                            "name",
                            "unit_name",
                            "description",
                            "image_path",
                            "supplier_name",
                            "manufacturer_name",
                            "category_name",
                        )
                    ).lower()
                ]

            if self.discount.get() == "0-11%":
                data = [row for row in data if 0 <= int(row["discount_percent"]) <= 11]
            elif self.discount.get() == "12-18%":
                data = [row for row in data if 12 <= int(row["discount_percent"]) <= 18]
            elif self.discount.get() == "19% и более":
                data = [row for row in data if int(row["discount_percent"]) >= 19]

            sort_keys = {
                "Количество": "stock_quantity",
                "Цена": "price",
                "Скидка": "discount_percent",
            }
            sort_key = sort_keys.get(self.sorting.get(), "stock_quantity")
            data.sort(key=lambda row: row[sort_key], reverse=self.direction.get() == "По убыванию")

        for child in self.cards.winfo_children():
            child.destroy()
        self.photos = []
        self.card_by_id = {}
        self.selected_id = None

        if not data:
            tk.Label(self.cards, text="Товары не найдены", bg=PRIMARY_BG, fg="#666666", font=(FONT_FAMILY, 14)).pack(
                pady=28)
            return

        for row in data:
            self.card(row)

    def card(self, row):
        price = float(row["price"])
        discount = int(row["discount_percent"] or 0)
        final_price = price * (100 - discount) / 100

        # Определяем цвета для карточки
        if row["stock_quantity"] == 0:
            bg, fg = OUT_OF_STOCK_BG, "black"
        elif discount > 15:
            bg, fg = DISCOUNT_BG, "white"
        else:
            bg, fg = PRIMARY_BG, "black"

        # Внешняя рамка
        outer = tk.Frame(self.cards, bg="black", padx=2, pady=2)
        outer.pack(fill="x", padx=12, pady=6)
        self.card_by_id[row["product_id"]] = outer

        # Внутренняя карточка
        inner = tk.Frame(outer, bg=bg)
        inner.pack(fill="x")

        # Фото товара
        photo = tk.Frame(inner, bg=bg, width=160, height=112)
        photo.pack(side="left", padx=8, pady=8)
        photo.pack_propagate(False)
        self.add_photo(photo, row["image_path"], bg, fg)

        # Текстовая информация
        text_box = tk.Frame(inner, bg=bg)
        text_box.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=8)

        lines = [
            (f"{row['article']} | {row['name']}", (FONT_FAMILY, 12, "bold")),
            (f"Категория: {row['category_name']}", (FONT_FAMILY, 10)),
            (f"Производитель: {row['manufacturer_name']}", (FONT_FAMILY, 10)),
            (f"Поставщик: {row['supplier_name']}", (FONT_FAMILY, 10)),
            (f"Остаток: {row['stock_quantity']} {row['unit_name']} | Скидка: {discount}%", (FONT_FAMILY, 10)),
            (row["description"] or "", (FONT_FAMILY, 10)),
        ]
        for text, font in lines:
            tk.Label(text_box, text=text, bg=bg, fg=fg, font=font, anchor="w", justify="left", wraplength=760).pack(
                fill="x")

        # Цена
        price_box = tk.Frame(text_box, bg=bg)
        price_box.pack(fill="x", pady=(6, 0))
        if discount:
            tk.Label(price_box, text=money(price), bg=bg, fg="red", font=(FONT_FAMILY, 10, "overstrike")).pack(
                side="left")
            tk.Label(price_box, text=f"  {money(final_price)}", bg=bg, fg=fg, font=(FONT_FAMILY, 10, "bold")).pack(
                side="left")
        else:
            tk.Label(price_box, text=money(price), bg=bg, fg=fg, font=(FONT_FAMILY, 10, "bold")).pack(side="left")

        # Блок со скидкой
        discount_box = tk.Frame(inner, bg=bg, width=170, highlightbackground="black", highlightthickness=2)
        discount_box.pack(side="right", fill="both", padx=(0, 8), pady=8)
        discount_box.pack_propagate(False)
        tk.Label(
            discount_box,
            text=f"Действующая\nскидка\n\n{discount}%",
            bg=bg,
            fg=fg,
            justify="center",
            font=(FONT_FAMILY, 11, "bold"),
        ).pack(expand=True)

        # Функции для hover-эффекта
        original_bg = bg

        def on_hover_start(event):
            if self.selected_id != row["product_id"]:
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
            if self.selected_id != row["product_id"]:
                outer.config(bg="black")
                inner.config(bg=original_bg)
                for child in inner.winfo_children():
                    try:
                        child.config(bg=original_bg)
                        for subchild in child.winfo_children():
                            try:
                                subchild.config(bg=original_bg)
                            except:
                                pass
                    except:
                        pass

        # Привязываем события ко всем элементам карточки
        for widget in (
                outer, inner, photo, text_box, discount_box,
                *photo.winfo_children(), *text_box.winfo_children(), *discount_box.winfo_children()
        ):
            widget.bind("<Button-1>", lambda _event, product_id=row["product_id"]: self.select(product_id))
            widget.bind("<Double-1>", lambda _event: self.edit() if self.admin_allowed() else None)
            widget.bind("<Enter>", on_hover_start)
            widget.bind("<Leave>", on_hover_end)

    def add_photo(self, parent, image_path, bg, fg):
        width = int(parent.cget("width"))
        height = int(parent.cget("height"))
        photo = load_photo(product_photo_path(image_path))
        if photo:
            photo = fit_photo(photo, width, height)
            self.photos.append(photo)
            tk.Label(parent, image=photo, bg=bg).place(relx=0.5, rely=0.5, anchor="center")
        else:
            placeholder = load_photo(IMG_DIR / "picture.png")
            if placeholder:
                placeholder = fit_photo(placeholder, width, height)
                self.photos.append(placeholder)
                tk.Label(parent, image=placeholder, bg=bg).place(relx=0.5, rely=0.5, anchor="center")
            else:
                tk.Label(parent, text="Фото", bg=bg, fg=fg).place(relx=0.5, rely=0.5, anchor="center")

    def select(self, product_id):
        self.selected_id = product_id
        for card in self.cards.winfo_children():
            card.config(bg="black")
        self.card_by_id[product_id].config(bg=ACCENT_BG)

    def selected(self):
        if not self.selected_id:
            messagebox.showerror("Ошибка", "Выберите товар.")
            return None
        return next(row for row in self.data if row["product_id"] == self.selected_id)

    def add(self):
        ProductForm(self.win, self)

    def edit(self):
        row = self.selected()
        if row:
            ProductForm(self.win, self, row)

    def delete(self):
        row = self.selected()
        if not row or not messagebox.askyesno("Удаление", f"Удалить {row['name']}?"):
            return
        try:
            count_query = select(func.count().label("count")).select_from(order_items).where(
                order_items.c.product_id == row["product_id"])
            if get_one(count_query)["count"]:
                messagebox.showerror("Ошибка", "Товар есть в заказе, удаление запрещено.")
                return
            with engine.begin() as connection:
                connection.execute(delete(products).where(products.c.product_id == row["product_id"]))
            self.load()
        except Exception as err:
            messagebox.showerror("Ошибка БД", f"Не удалось удалить товар:\n{err}")


class ProductForm:
    def __init__(self, root, owner, row=None):
        self.root = root
        self.owner = owner
        self.row = row
        self.lookups = {
            "supplier_id": list(
                get_all(select(suppliers.c.supplier_id.label("id"), suppliers.c.name).order_by(suppliers.c.name))),
            "manufacturer_id": list(
                get_all(select(manufacturers.c.manufacturer_id.label("id"), manufacturers.c.name).order_by(
                    manufacturers.c.name))
            ),
            "category_id": list(
                get_all(select(categories.c.category_id.label("id"), categories.c.name).order_by(categories.c.name))),
        }
        self.fields = {}
        self.image = tk.StringVar(value=row["image_path"] if row else "picture.png")
        self.win = tk.Toplevel(root)
        self.win.title("Товар")
        self.win.configure(bg=PRIMARY_BG)
        set_window_icon(self.win)
        self.build()

    def build(self):
        title = "Редактирование товара" if self.row else "Добавление товара"
        tk.Label(self.win, text=title, bg=SECONDARY_BG, fg="white", font=(FONT_FAMILY, 14, "bold")).pack(fill="x",
                                                                                                         padx=10,
                                                                                                         pady=(10, 0))

        form = tk.Frame(self.win, bg=PRIMARY_BG)
        form.pack(padx=10, pady=10)

        specs = [
            ("article", "Артикул", "entry"),
            ("name", "Наименование", "entry"),
            ("category_id", "Категория", "combo"),
            ("description", "Описание", "entry"),
            ("manufacturer_id", "Производитель", "combo"),
            ("supplier_id", "Поставщик", "combo"),
            ("price", "Цена", "entry"),
            ("unit_name", "Ед. измерения", "entry"),
            ("stock_quantity", "Остаток", "entry"),
            ("discount_percent", "Скидка", "entry"),
        ]

        for index, (key, label, kind) in enumerate(specs):
            tk.Label(form, text=label, bg=PRIMARY_BG).grid(row=index, column=0, sticky="w", pady=3)
            if kind == "combo":
                widget = ttk.Combobox(form, values=[item["name"] for item in self.lookups[key]], state="readonly",
                                      width=38)
                if self.row:
                    widget.set(by_id(self.lookups[key], self.row[key]))
                elif self.lookups[key]:
                    widget.current(0)
            else:
                widget = tk.Entry(form, width=41)
                if self.row:
                    widget.insert(0, str(self.row[key]))
            widget.grid(row=index, column=1, pady=3)
            self.fields[key] = widget

        tk.Button(form, text="Фото", command=self.choose_image).grid(row=len(specs), column=0, pady=5)
        tk.Entry(form, textvariable=self.image, width=41).grid(row=len(specs), column=1, pady=5)

        buttons = tk.Frame(self.win, bg=PRIMARY_BG)
        buttons.pack(pady=(0, 10))
        tk.Button(buttons, text="Сохранить", command=self.save, bg=ACCENT_BG, fg="white",
                  activeforeground="white").pack(side="left", padx=5)
        tk.Button(buttons, text="Отмена", command=self.win.destroy).pack(side="left", padx=5)

    def choose_image(self):
        filename = filedialog.askopenfilename(parent=self.win)
        if filename:
            self.image.set(Path(filename).name)

    def save(self):
        try:
            data = {
                "article": required(self.fields["article"].get(), "Артикул"),
                "name": required(self.fields["name"].get(), "Наименование"),
                "description": required(self.fields["description"].get(), "Описание"),
                "price": parse_float(self.fields["price"].get(), "Цена", min_value=0),
                "stock_quantity": parse_int(self.fields["stock_quantity"].get(), "Остаток", min_value=0),
                "discount_percent": parse_int(self.fields["discount_percent"].get(), "Скидка", min_value=0,
                                              max_value=100),
                "image_path": self.image.get().strip() or "picture.png",
                "unit_name": required(self.fields["unit_name"].get(), "Ед. измерения"),
                "supplier_id": id_by_name(self.lookups["supplier_id"], self.fields["supplier_id"].get()),
                "manufacturer_id": id_by_name(self.lookups["manufacturer_id"], self.fields["manufacturer_id"].get()),
                "category_id": id_by_name(self.lookups["category_id"], self.fields["category_id"].get()),
            }
            with engine.begin() as connection:
                if self.row:
                    connection.execute(
                        update(products).where(products.c.product_id == self.row["product_id"]).values(**data))
                else:
                    connection.execute(insert(products).values(**data))
            self.win.destroy()
            self.owner.load()
        except Exception as err:
            messagebox.showerror("Ошибка", str(err), parent=self.win)