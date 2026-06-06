"""Окно входа и главное меню."""

from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from sqlalchemy import select

from db_connection import get_one, roles, users
from orders import OrderList
from products import ACCENT_BG, PRIMARY_BG, SECONDARY_BG, ProductList, fit_photo, load_photo, set_window_icon

APP_DIR = Path(__file__).resolve().parent
IMG_DIR = APP_DIR / "import"
FONT_FAMILY = "Arial"
FONT_SIZE = 10

ADMIN_ROLE_ID = 1
MANAGER_ROLE_ID = 2


class Login:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_window(self.root)
        self.root.title("Вход")
        self.root.geometry("500x500")
        set_window_icon(self.root)

        # Заголовок
        tk.Label(self.root, text="Вход", bg=SECONDARY_BG, fg="white",
                 font=(FONT_FAMILY, 14, "bold")).pack(fill="x", padx=20, pady=(16, 10))

        tk.Label(self.root, text="Магазин велосипедов",
                 font=(FONT_FAMILY, 16, "bold")).pack(pady=12)

        # Поля ввода
        tk.Label(self.root, text="Логин").pack()
        self.login = tk.Entry(self.root, width=28)
        self.login.pack()

        tk.Label(self.root, text="Пароль").pack()
        self.password = tk.Entry(self.root, width=28, show="*")
        self.password.pack()

        # Кнопки
        tk.Button(self.root, text="Войти", command=self.auth,
                  width=20, bg=ACCENT_BG, fg="white",
                  activeforeground="white").pack(pady=8)
        tk.Button(self.root, text="Гость", command=self.guest,
                  width=20).pack()

        self.root.mainloop()

    def setup_window(self, window):
        window.option_add("*Font", f"{{{FONT_FAMILY}}} {FONT_SIZE}")
        window.option_add("*Background", PRIMARY_BG)
        window.option_add("*Button.Foreground", "black")
        window.option_add("*Button.ActiveForeground", "black")
        window.configure(bg=PRIMARY_BG)

    def auth(self):
        query = (
            select(
                users.c.user_id,
                users.c.full_name,
                users.c.role_id,
                roles.c.name.label("role"),
            )
            .join(roles, roles.c.role_id == users.c.role_id)
            .where(users.c.login == self.login.get(),
                   users.c.password == self.password.get())
        )
        try:
            user = get_one(query)
        except Exception as err:
            messagebox.showerror("Ошибка БД",
                                 f"Не удалось выполнить авторизацию:\n\n{err}",
                                 parent=self.root)
            return

        if not user:
            messagebox.showerror("Ошибка", "Неверный логин или пароль.",
                                 parent=self.root)
            return

        messagebox.showinfo("Успех", f"Добро пожаловать, {user['full_name']}!",
                            parent=self.root)
        self.root.destroy()
        Main(user["role_id"], user["role"], user["full_name"], user["user_id"])

    def guest(self):
        messagebox.showinfo("Гость", "Вы вошли как гость. У вас будут ограниченные права.",
                            parent=self.root)
        self.root.destroy()
        Main(None, "Гость", "Гость", None)


class Main:
    def __init__(self, role_id, role, name, user_id):
        self.role_id = role_id
        self.role = role
        self.name = name
        self.user_id = user_id
        self.is_admin = role_id == ADMIN_ROLE_ID
        self.admin_or_manager = role_id in (ADMIN_ROLE_ID, MANAGER_ROLE_ID)

        self.root = tk.Tk()
        Login.setup_window(self, self.root)
        self.root.title("Главное меню")
        self.root.geometry("420x330")
        set_window_icon(self.root)

        # Имя пользователя
        tk.Label(self.root, text=name, font=(FONT_FAMILY, 10)).pack(
            anchor="ne", padx=10, pady=(8, 0))

        # Логотип
        self.logo_photo = load_photo(IMG_DIR / "icon.png")
        if self.logo_photo:
            self.logo_photo = fit_photo(self.logo_photo, 76, 76)
            tk.Label(self.root, image=self.logo_photo).pack(pady=(14, 4))

        # Заголовок
        tk.Label(self.root, text="Главное меню", bg=SECONDARY_BG, fg="white",
                 font=(FONT_FAMILY, 14, "bold")).pack(fill="x", padx=24, pady=(0, 8))
        tk.Label(self.root, text="Магазин велосипедов",
                 font=(FONT_FAMILY, 16, "bold")).pack(pady=(0, 8))

        # Кнопки
        tk.Button(self.root, text="Товары", command=self.products,
                  width=28, height=2, bg=ACCENT_BG, fg="white",
                  activeforeground="white").pack(pady=5)

        if self.admin_or_manager:
            tk.Button(self.root, text="Заказы", command=self.orders,
                      width=28, height=2).pack(pady=5)

        tk.Button(self.root, text="Выход", command=self.logout,
                  width=28).pack(pady=12)

        self.root.mainloop()

    def products(self):
        ProductList(self.root, self.is_admin, self.admin_or_manager, self.name)

    def orders(self):
        OrderList(self.root, self.is_admin, self.name)

    def logout(self):
        self.root.destroy()
        Login()


if __name__ == "__main__":
    Login()