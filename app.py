"""
ShopEasy E-Commerce GUI
Single-file Tkinter frontend wrapping the existing backend logic.
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sys, os

# ── ensure imports from this directory ──────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from store import Store
from product import Electronics, Clothing
from payment import PAYMENT_METHODS, PAYMENT_METHOD_DISPLAY
from utils import (
    format_currency, is_valid_email, is_valid_password, is_valid_username,
    ECommerceError, InvalidInputError, AuthenticationError,
)

# ── Palette ──────────────────────────────────────────────────────────────────
BG       = "#0f0f1a"
PANEL    = "#1a1a2e"
CARD     = "#16213e"
ACCENT   = "#e94560"
ACCENT2  = "#0f3460"
FG       = "#eaeaea"
FG_DIM   = "#8888aa"
SUCCESS  = "#2ecc71"
WARNING  = "#f39c12"
ENTRY_BG = "#0d0d1f"
BORDER   = "#2a2a4a"

FONT_TITLE  = ("Segoe UI", 18, "bold")
FONT_HEAD   = ("Segoe UI", 12, "bold")
FONT_BODY   = ("Segoe UI", 10)
FONT_SMALL  = ("Segoe UI", 9)
FONT_MONO   = ("Consolas", 9)


# ── Reusable widget helpers ───────────────────────────────────────────────────
def styled_btn(parent, text, cmd, accent=False, danger=False, small=False):
    bg = ACCENT if danger else (ACCENT2 if accent else "#2a2a4a")
    f  = FONT_SMALL if small else FONT_BODY
    b  = tk.Button(parent, text=text, command=cmd,
                   bg=bg, fg=FG, activebackground=ACCENT, activeforeground=FG,
                   relief="flat", font=f, cursor="hand2",
                   padx=10 if small else 14, pady=4 if small else 7,
                   bd=0, highlightthickness=0)
    b.bind("<Enter>", lambda e: b.config(bg=ACCENT))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    return b


def styled_entry(parent, show=None, width=30):
    e = tk.Entry(parent, bg=ENTRY_BG, fg=FG, insertbackground=FG,
                 relief="flat", font=FONT_BODY, show=show, width=width,
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=ACCENT)
    return e


def styled_label(parent, text, fg=None, font=None, **kw):
    return tk.Label(parent, text=text, bg=PANEL,
                    fg=fg or FG, font=font or FONT_BODY, **kw)


def make_tree(parent, columns, col_widths=None, height=12):
    style = ttk.Style()
    style.theme_use("default")
    style.configure("Dark.Treeview",
                    background=CARD, foreground=FG,
                    fieldbackground=CARD, rowheight=24,
                    font=FONT_SMALL, borderwidth=0)
    style.configure("Dark.Treeview.Heading",
                    background=ACCENT2, foreground=FG,
                    font=("Segoe UI", 9, "bold"), relief="flat")
    style.map("Dark.Treeview", background=[("selected", ACCENT)])

    tree = ttk.Treeview(parent, columns=columns, show="headings",
                        style="Dark.Treeview", height=height)
    for i, col in enumerate(columns):
        w = (col_widths[i] if col_widths else 120)
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="w")

    sb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    tree.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    return tree


def ask_string(title, prompt, parent, show=None):
    d = tk.Toplevel(parent)
    d.title(title)
    d.config(bg=PANEL)
    d.resizable(False, False)
    d.grab_set()
    tk.Label(d, text=prompt, bg=PANEL, fg=FG, font=FONT_BODY).pack(padx=20, pady=(16, 6))
    e = styled_entry(d, show=show, width=32)
    e.pack(padx=20, pady=(0, 10))
    e.focus_set()
    result = [None]

    def ok():
        result[0] = e.get().strip()
        d.destroy()

    e.bind("<Return>", lambda ev: ok())
    styled_btn(d, "OK", ok, accent=True).pack(pady=(0, 14))
    d.wait_window()
    return result[0]


def ask_choice(title, prompt, choices, parent):
    d = tk.Toplevel(parent)
    d.title(title)
    d.config(bg=PANEL)
    d.resizable(False, False)
    d.grab_set()
    tk.Label(d, text=prompt, bg=PANEL, fg=FG, font=FONT_BODY).pack(padx=20, pady=(16, 8))
    var = tk.StringVar(value=choices[0])
    for c in choices:
        tk.Radiobutton(d, text=c, variable=var, value=c,
                       bg=PANEL, fg=FG, selectcolor=ACCENT2,
                       activebackground=PANEL, font=FONT_BODY).pack(anchor="w", padx=30)
    result = [None]

    def ok():
        result[0] = var.get()
        d.destroy()

    styled_btn(d, "Confirm", ok, accent=True).pack(pady=14)
    d.wait_window()
    return result[0]


# ── Dialog helpers ────────────────────────────────────────────────────────────
def info(msg):  messagebox.showinfo("ShopEasy", msg)
def err(msg):   messagebox.showerror("ShopEasy", msg)
def warn(msg):  messagebox.showwarning("ShopEasy", msg)
def confirm(msg): return messagebox.askyesno("ShopEasy", msg)


# ══════════════════════════════════════════════════════════════════════════════
# Main Application
# ══════════════════════════════════════════════════════════════════════════════
class ShopEasyApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ShopEasy E-Commerce Portal")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.config(bg=BG)

        self.store = Store("ShopEasy E-Commerce Portal")
        self.store.load_data()
        self.current_user = None

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Sidebar
        self.sidebar = tk.Frame(self, bg=PANEL, width=200)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="ShopEasy", bg=PANEL,
                 fg=ACCENT, font=("Segoe UI", 16, "bold")).pack(pady=(22, 4))
        tk.Label(self.sidebar, text="E-Commerce Portal", bg=PANEL,
                 fg=FG_DIM, font=FONT_SMALL).pack(pady=(0, 18))

        self.user_label = tk.Label(self.sidebar, text="Not logged in",
                                   bg=PANEL, fg=FG_DIM, font=FONT_SMALL,
                                   wraplength=160)
        self.user_label.pack(pady=(0, 12))

        sep = tk.Frame(self.sidebar, bg=BORDER, height=1)
        sep.pack(fill="x", padx=12, pady=6)

        self._nav_buttons = {}
        nav_items = [
            ("🏠  Products",    "products"),
            ("🛒  Cart",        "cart"),
            ("❤  Wishlist",    "wishlist"),
            ("📦  My Orders",   "orders"),
            ("📄  Invoices",    "invoices"),
        ]
        for label, key in nav_items:
            b = tk.Button(self.sidebar, text=label, bg=PANEL, fg=FG,
                          activebackground=ACCENT2, activeforeground=FG,
                          relief="flat", font=FONT_BODY, anchor="w",
                          padx=18, pady=9, bd=0, highlightthickness=0,
                          cursor="hand2",
                          command=lambda k=key: self._show_panel(k))
            b.pack(fill="x", padx=0)
            self._nav_buttons[key] = b

        sep2 = tk.Frame(self.sidebar, bg=BORDER, height=1)
        sep2.pack(fill="x", padx=12, pady=6)

        # Admin section (hidden unless admin)
        self.admin_frame = tk.Frame(self.sidebar, bg=PANEL)
        tk.Label(self.admin_frame, text="ADMIN", bg=PANEL,
                 fg=ACCENT, font=FONT_SMALL).pack(anchor="w", padx=18)
        for label, key in [("📋  Reports", "reports"), ("⚙  Manage Orders", "manage_orders")]:
            b = tk.Button(self.admin_frame, text=label, bg=PANEL, fg=FG,
                          activebackground=ACCENT2, activeforeground=FG,
                          relief="flat", font=FONT_BODY, anchor="w",
                          padx=18, pady=9, bd=0, highlightthickness=0,
                          cursor="hand2",
                          command=lambda k=key: self._show_panel(k))
            b.pack(fill="x")
            self._nav_buttons[key] = b

        # Auth buttons at bottom
        self.sidebar.pack_propagate(False)
        self.auth_frame = tk.Frame(self.sidebar, bg=PANEL)
        self.auth_frame.pack(side="bottom", fill="x", pady=14, padx=12)

        self.btn_login    = styled_btn(self.auth_frame, "Login",    self._login, accent=True)
        self.btn_register = styled_btn(self.auth_frame, "Register", self._register_user)
        self.btn_logout   = styled_btn(self.auth_frame, "Logout",   self._logout, danger=True)

        self.btn_login.pack(fill="x", pady=3)
        self.btn_register.pack(fill="x", pady=3)

        # Main content area
        self.content = tk.Frame(self, bg=BG)
        self.content.pack(side="right", fill="both", expand=True)

        self._panels = {}
        for key in ["products", "cart", "wishlist", "orders", "invoices",
                    "reports", "manage_orders", "profile"]:
            frame = tk.Frame(self.content, bg=BG)
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            self._panels[key] = frame

        self._build_products_panel()
        self._build_cart_panel()
        self._build_wishlist_panel()
        self._build_orders_panel()
        self._build_invoices_panel()
        self._build_reports_panel()
        self._build_manage_orders_panel()

        self._show_panel("products")

    def _show_panel(self, key):
        for k, f in self._panels.items():
            f.lower()
        self._panels[key].lift()
        for k, b in self._nav_buttons.items():
            b.config(bg=ACCENT2 if k == key else PANEL)
        # Refresh data on switch
        refresh = {
            "products":      self._refresh_products,
            "cart":          self._refresh_cart,
            "wishlist":      self._refresh_wishlist,
            "orders":        self._refresh_orders,
            "invoices":      self._refresh_invoices,
            "reports":       self._refresh_reports,
            "manage_orders": self._refresh_manage_orders,
        }
        if key in refresh:
            refresh[key]()

    # ── Auth ──────────────────────────────────────────────────────────────────
    def _update_auth_ui(self):
        if self.current_user:
            role = "Admin" if self.current_user.is_admin() else "Customer"
            self.user_label.config(
                text=f"👤 {self.current_user.username}\n({role})",
                fg=SUCCESS)
            self.btn_login.pack_forget()
            self.btn_register.pack_forget()
            self.btn_logout.pack(fill="x", pady=3)
            if self.current_user.is_admin():
                self.admin_frame.pack(fill="x", pady=(0, 4))
            else:
                self.admin_frame.pack_forget()
        else:
            self.user_label.config(text="Not logged in", fg=FG_DIM)
            self.btn_logout.pack_forget()
            self.btn_login.pack(fill="x", pady=3)
            self.btn_register.pack(fill="x", pady=3)
            self.admin_frame.pack_forget()

    def _login(self):
        d = tk.Toplevel(self)
        d.title("Login")
        d.config(bg=PANEL)
        d.resizable(False, False)
        d.grab_set()

        tk.Label(d, text="Login to ShopEasy", bg=PANEL,
                 fg=ACCENT, font=FONT_TITLE).pack(pady=(20, 16), padx=30)

        for label, attr, show in [("Username", "u", None), ("Password", "p", "•")]:
            tk.Label(d, text=label, bg=PANEL, fg=FG_DIM, font=FONT_SMALL).pack(anchor="w", padx=30)
            e = styled_entry(d, show=show, width=34)
            e.pack(padx=30, pady=(2, 10))
            setattr(d, f"e_{attr}", e)

        def do_login():
            u = d.e_u.get().strip()
            p = d.e_p.get().strip()
            matching = [x for x in self.store._users.values()
                        if x.username.lower() == u.lower()]
            if not matching or not matching[0].check_password(p):
                err("Invalid username or password.")
                return
            self.current_user = matching[0]
            d.destroy()
            self._update_auth_ui()
            self._show_panel("products")
            info(f"Welcome back, {self.current_user.full_name or self.current_user.username}!")

        d.e_p.bind("<Return>", lambda ev: do_login())
        styled_btn(d, "Login", do_login, accent=True).pack(pady=(4, 20), padx=30, fill="x")
        d.e_u.focus_set()

    def _register_user(self):
        d = tk.Toplevel(self)
        d.title("Register")
        d.config(bg=PANEL)
        d.resizable(False, False)
        d.grab_set()

        tk.Label(d, text="Create Account", bg=PANEL,
                 fg=ACCENT, font=FONT_TITLE).pack(pady=(20, 16), padx=30)

        fields = [
            ("Username (3-20 chars)", "username", None),
            ("Password (6+ chars, 1 upper, 1 digit)", "password", "•"),
            ("Email", "email", None),
            ("Full Name", "full_name", None),
            ("Phone", "phone", None),
            ("Address", "address", None),
        ]
        entries = {}
        for label, key, show in fields:
            tk.Label(d, text=label, bg=PANEL, fg=FG_DIM, font=FONT_SMALL).pack(anchor="w", padx=30)
            e = styled_entry(d, show=show, width=36)
            e.pack(padx=30, pady=(2, 8))
            entries[key] = e

        def do_register():
            data = {k: e.get().strip() for k, e in entries.items()}
            if not is_valid_username(data["username"]):
                err("Username must be 3-20 alphanumeric characters or underscores.")
                return
            existing_users = [u.username.lower() for u in self.store._users.values()]
            if data["username"].lower() in existing_users:
                err(f"Username '{data['username']}' is already taken.")
                return
            if not is_valid_password(data["password"]):
                err("Password must be 6+ chars with at least one uppercase and one digit.")
                return
            if not is_valid_email(data["email"]):
                err("Please enter a valid email address.")
                return
            existing_emails = [u.email for u in self.store._users.values()]
            if data["email"].lower() in existing_emails:
                err(f"Email '{data['email']}' is already registered.")
                return
            from user import User
            try:
                user = User(username=data["username"], password=data["password"],
                            email=data["email"], full_name=data["full_name"],
                            phone=data["phone"], address=data["address"], role="customer")
                self.store._users[user.user_id] = user
                d.destroy()
                info(f"Registered successfully! You can now log in as '{data['username']}'.")
            except Exception as ex:
                err(str(ex))

        styled_btn(d, "Register", do_register, accent=True).pack(pady=(4, 20), padx=30, fill="x")
        entries["username"].focus_set()

    def _logout(self):
        if confirm("Log out?"):
            self.store.save_data()
            self.current_user = None
            self._update_auth_ui()
            self._show_panel("products")

    # ── Products Panel ────────────────────────────────────────────────────────
    def _build_products_panel(self):
        p = self._panels["products"]
        p.config(bg=BG)

        # Header row
        hdr = tk.Frame(p, bg=BG)
        hdr.pack(fill="x", padx=20, pady=(18, 8))
        tk.Label(hdr, text="Product Catalog", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(side="left")

        btn_row = tk.Frame(hdr, bg=BG)
        btn_row.pack(side="right")
        styled_btn(btn_row, "Add Product", self._add_product, accent=True, small=True).pack(side="left", padx=4)

        # Search bar
        sf = tk.Frame(p, bg=BG)
        sf.pack(fill="x", padx=20, pady=(0, 10))
        tk.Label(sf, text="Search:", bg=BG, fg=FG_DIM, font=FONT_BODY).pack(side="left")
        self.product_search = styled_entry(sf, width=28)
        self.product_search.pack(side="left", padx=8)
        self.product_search.bind("<KeyRelease>", lambda e: self._refresh_products())

        self.category_var = tk.StringVar(value="All")
        for cat in ["All", "Electronics", "Clothing"]:
            tk.Radiobutton(sf, text=cat, variable=self.category_var, value=cat,
                           bg=BG, fg=FG, selectcolor=ACCENT2,
                           activebackground=BG, font=FONT_SMALL,
                           command=self._refresh_products).pack(side="left", padx=4)

        # Treeview
        tf = tk.Frame(p, bg=BG)
        tf.pack(fill="both", expand=True, padx=20, pady=(0, 8))
        cols = ["ID", "Name", "Type", "Price", "Stock", "Details"]
        widths = [110, 180, 90, 90, 60, 220]
        self.product_tree = make_tree(tf, cols, widths, height=16)

        # Action buttons
        af = tk.Frame(p, bg=BG)
        af.pack(fill="x", padx=20, pady=(0, 14))
        styled_btn(af, "Add to Cart",     self._product_add_cart,     small=True).pack(side="left", padx=4)
        styled_btn(af, "Add to Wishlist", self._product_add_wishlist,  small=True).pack(side="left", padx=4)
        styled_btn(af, "Edit Product",    self._edit_product,          small=True).pack(side="left", padx=4)
        styled_btn(af, "Delete Product",  self._delete_product, danger=True, small=True).pack(side="left", padx=4)

    def _refresh_products(self):
        tree = self.product_tree
        for row in tree.get_children():
            tree.delete(row)

        query = self.product_search.get().strip().lower()
        cat   = self.category_var.get()

        for p in self.store._products.values():
            if cat != "All" and p.__class__.__name__ != cat:
                continue
            if query and query not in p.name.lower() and query not in p.product_id.lower():
                continue
            if isinstance(p, Electronics):
                details = f"Brand: {p.brand} | Warranty: {p.warranty_years}yr"
            elif isinstance(p, Clothing):
                details = f"Size: {p.size} | Material: {p.material}"
            else:
                details = p.description[:30]
            tree.insert("", "end", iid=p.product_id,
                        values=(p.product_id, p.name, p.__class__.__name__,
                                format_currency(p.price), p.stock, details))

    def _selected_product(self):
        sel = self.product_tree.selection()
        if not sel:
            warn("Please select a product first.")
            return None
        pid = sel[0]
        return self.store._products.get(pid)

    def _product_add_cart(self):
        if not self.current_user:
            err("Please login first.")
            return
        prod = self._selected_product()
        if not prod:
            return
        if not prod.is_in_stock():
            err(f"'{prod.name}' is out of stock.")
            return
        qty_str = ask_string("Add to Cart", f"Quantity (max {prod.stock}):", self)
        if not qty_str:
            return
        try:
            qty = int(qty_str)
            if qty < 1 or qty > prod.stock:
                raise ValueError
        except ValueError:
            err(f"Please enter a number between 1 and {prod.stock}.")
            return
        cart = self.store._get_or_create_cart(self.current_user.user_id)
        try:
            cart.add_product(prod, qty)
            info(f"Added {qty}× '{prod.name}' to cart.")
        except ECommerceError as ex:
            err(str(ex))

    def _product_add_wishlist(self):
        if not self.current_user:
            err("Please login first.")
            return
        prod = self._selected_product()
        if not prod:
            return
        wl = self.store._get_or_create_wishlist(self.current_user.user_id)
        try:
            wl.add_product(prod)
            info(f"'{prod.name}' added to your wishlist.")
        except ECommerceError as ex:
            err(str(ex))

    def _add_product(self):
        if not self.current_user or not self.current_user.is_admin():
            err("Only administrators can add products.")
            return
        d = tk.Toplevel(self)
        d.title("Add Product")
        d.config(bg=PANEL)
        d.resizable(False, False)
        d.grab_set()

        tk.Label(d, text="Add New Product", bg=PANEL, fg=ACCENT,
                 font=FONT_TITLE).grid(row=0, column=0, columnspan=2, pady=(18, 14), padx=24)

        ptype_var = tk.StringVar(value="Electronics")
        tf = tk.Frame(d, bg=PANEL)
        tf.grid(row=1, column=0, columnspan=2, padx=24, pady=(0, 10))
        tk.Label(tf, text="Type:", bg=PANEL, fg=FG, font=FONT_BODY).pack(side="left")
        for t in ["Electronics", "Clothing"]:
            tk.Radiobutton(tf, text=t, variable=ptype_var, value=t,
                           bg=PANEL, fg=FG, selectcolor=ACCENT2,
                           activebackground=PANEL, font=FONT_BODY).pack(side="left", padx=8)

        base_fields = [("Name", "name"), ("Price (Rs.)", "price"),
                       ("Stock", "stock"), ("Description", "desc")]
        elec_fields = [("Brand", "brand"), ("Warranty (years)", "warranty")]
        cloth_fields = [("Material", "material")]

        entries = {}
        row = 2
        for label, key in base_fields:
            tk.Label(d, text=label, bg=PANEL, fg=FG_DIM,
                     font=FONT_SMALL).grid(row=row, column=0, sticky="w", padx=24, pady=3)
            e = styled_entry(d, width=28)
            e.grid(row=row, column=1, padx=24, pady=3)
            entries[key] = e
            row += 1

        extra_frame = tk.Frame(d, bg=PANEL)
        extra_frame.grid(row=row, column=0, columnspan=2, sticky="ew", padx=24)
        extra_entries = {}
        row += 1

        size_var = tk.StringVar(value="M")

        def rebuild_extra(*_):
            for w in extra_frame.winfo_children():
                w.destroy()
            extra_entries.clear()
            if ptype_var.get() == "Electronics":
                for i, (label, key) in enumerate(elec_fields):
                    tk.Label(extra_frame, text=label, bg=PANEL, fg=FG_DIM,
                             font=FONT_SMALL).grid(row=i, column=0, sticky="w", pady=3)
                    e = styled_entry(extra_frame, width=28)
                    e.grid(row=i, column=1, padx=8, pady=3)
                    extra_entries[key] = e
            else:
                for i, (label, key) in enumerate(cloth_fields):
                    tk.Label(extra_frame, text=label, bg=PANEL, fg=FG_DIM,
                             font=FONT_SMALL).grid(row=i, column=0, sticky="w", pady=3)
                    e = styled_entry(extra_frame, width=28)
                    e.grid(row=i, column=1, padx=8, pady=3)
                    extra_entries[key] = e
                sizes_frame = tk.Frame(extra_frame, bg=PANEL)
                sizes_frame.grid(row=len(cloth_fields), column=0, columnspan=2, sticky="w", pady=3)
                tk.Label(sizes_frame, text="Size:", bg=PANEL, fg=FG_DIM,
                         font=FONT_SMALL).pack(side="left")
                for s in ["XS", "S", "M", "L", "XL", "XXL"]:
                    tk.Radiobutton(sizes_frame, text=s, variable=size_var, value=s,
                                   bg=PANEL, fg=FG, selectcolor=ACCENT2,
                                   activebackground=PANEL, font=FONT_SMALL).pack(side="left", padx=3)

        ptype_var.trace_add("write", rebuild_extra)
        rebuild_extra()

        def do_add():
            try:
                name  = entries["name"].get().strip()
                price = float(entries["price"].get().strip())
                stock = int(entries["stock"].get().strip())
                desc  = entries["desc"].get().strip()
                if not name:
                    raise ValueError("Name cannot be empty.")
                if ptype_var.get() == "Electronics":
                    brand    = extra_entries.get("brand", None)
                    brand    = brand.get().strip() if brand else "Generic"
                    warranty = extra_entries.get("warranty", None)
                    warranty = int(warranty.get().strip()) if warranty else 1
                    prod = Electronics(name=name, price=price, stock=stock,
                                       description=desc, brand=brand, warranty_years=warranty)
                else:
                    material = extra_entries.get("material", None)
                    material = material.get().strip() if material else "Cotton"
                    prod = Clothing(name=name, price=price, stock=stock,
                                   description=desc, material=material, size=size_var.get())
                self.store._products[prod.product_id] = prod
                d.destroy()
                self._refresh_products()
                info(f"Product '{name}' added successfully!")
            except Exception as ex:
                err(str(ex))

        styled_btn(d, "Add Product", do_add, accent=True).grid(
            row=row+1, column=0, columnspan=2, pady=16, padx=24, sticky="ew")

    def _edit_product(self):
        if not self.current_user or not self.current_user.is_admin():
            err("Only administrators can edit products.")
            return
        prod = self._selected_product()
        if not prod:
            return

        d = tk.Toplevel(self)
        d.title("Edit Product")
        d.config(bg=PANEL)
        d.resizable(False, False)
        d.grab_set()

        tk.Label(d, text=f"Edit: {prod.name}", bg=PANEL, fg=ACCENT,
                 font=FONT_HEAD).pack(pady=(16, 12), padx=24)

        fields = [("Name", prod.name), ("Price", str(prod.price)),
                  ("Stock", str(prod.stock)), ("Description", prod.description)]
        if isinstance(prod, Electronics):
            fields += [("Brand", prod.brand), ("Warranty (yrs)", str(prod.warranty_years))]
        elif isinstance(prod, Clothing):
            fields += [("Material", prod.material)]

        entries = {}
        for label, val in fields:
            row = tk.Frame(d, bg=PANEL)
            row.pack(fill="x", padx=24, pady=3)
            tk.Label(row, text=label, bg=PANEL, fg=FG_DIM,
                     font=FONT_SMALL, width=14, anchor="w").pack(side="left")
            e = styled_entry(row, width=28)
            e.insert(0, val)
            e.pack(side="left", padx=8)
            entries[label] = e

        def do_save():
            try:
                v = {k: e.get().strip() for k, e in entries.items()}
                if v["Name"]:           prod.name        = v["Name"]
                if v["Price"]:          prod.price       = float(v["Price"])
                if v["Stock"]:          prod.stock       = int(v["Stock"])
                if v["Description"]:    prod.description = v["Description"]
                if isinstance(prod, Electronics):
                    if v.get("Brand"):           prod.brand          = v["Brand"]
                    if v.get("Warranty (yrs)"): prod.warranty_years = int(v["Warranty (yrs)"])
                elif isinstance(prod, Clothing):
                    if v.get("Material"):        prod.material       = v["Material"]
                d.destroy()
                self._refresh_products()
                info("Product updated.")
            except Exception as ex:
                err(str(ex))

        styled_btn(d, "Save Changes", do_save, accent=True).pack(pady=(8, 18), padx=24, fill="x")

    def _delete_product(self):
        if not self.current_user or not self.current_user.is_admin():
            err("Only administrators can delete products.")
            return
        prod = self._selected_product()
        if not prod:
            return
        if confirm(f"Delete '{prod.name}'? This cannot be undone."):
            del self.store._products[prod.product_id]
            self._refresh_products()
            info("Product deleted.")

    # ── Cart Panel ────────────────────────────────────────────────────────────
    def _build_cart_panel(self):
        p = self._panels["cart"]
        p.config(bg=BG)

        hdr = tk.Frame(p, bg=BG)
        hdr.pack(fill="x", padx=20, pady=(18, 8))
        tk.Label(hdr, text="Shopping Cart", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(side="left")

        tf = tk.Frame(p, bg=BG)
        tf.pack(fill="both", expand=True, padx=20, pady=(0, 6))
        cols = ["Product ID", "Name", "Unit Price", "Qty", "Subtotal"]
        widths = [120, 200, 100, 60, 110]
        self.cart_tree = make_tree(tf, cols, widths, height=14)

        self.cart_total_lbl = tk.Label(p, text="Total: Rs.0.00",
                                       bg=BG, fg=SUCCESS, font=FONT_HEAD)
        self.cart_total_lbl.pack(anchor="e", padx=24, pady=4)

        af = tk.Frame(p, bg=BG)
        af.pack(fill="x", padx=20, pady=(0, 14))
        styled_btn(af, "Update Qty",   self._cart_update_qty, small=True).pack(side="left", padx=4)
        styled_btn(af, "Remove Item",  self._cart_remove,     danger=True, small=True).pack(side="left", padx=4)
        styled_btn(af, "Clear Cart",   self._cart_clear,      danger=True, small=True).pack(side="left", padx=4)
        styled_btn(af, "Place Order ▶", self._place_order, accent=True, small=True).pack(side="right", padx=4)

    def _refresh_cart(self):
        tree = self.cart_tree
        for row in tree.get_children():
            tree.delete(row)
        if not self.current_user:
            self.cart_total_lbl.config(text="Login to view cart.")
            return
        cart = self.store._carts.get(self.current_user.user_id)
        if not cart or cart.is_empty():
            self.cart_total_lbl.config(text="Cart is empty.")
            return
        total = 0
        for item in cart.items:
            sub = item.subtotal()
            total += sub
            tree.insert("", "end", iid=item.product_id,
                        values=(item.product_id, item.product_name,
                                format_currency(item.price), item.quantity,
                                format_currency(sub)))
        self.cart_total_lbl.config(text=f"Total: {format_currency(total)}")

    def _cart_update_qty(self):
        if not self.current_user:
            err("Please login first.")
            return
        sel = self.cart_tree.selection()
        if not sel:
            warn("Select an item first.")
            return
        pid = sel[0]
        cart = self.store._carts.get(self.current_user.user_id)
        prod = self.store._products.get(pid)
        max_stock = prod.stock if prod else 999
        qty_str = ask_string("Update Quantity", f"New quantity (max {max_stock}):", self)
        if not qty_str:
            return
        try:
            qty = int(qty_str)
        except ValueError:
            err("Please enter a valid number.")
            return
        try:
            cart.update_quantity(pid, qty, max_stock)
            self._refresh_cart()
        except ECommerceError as ex:
            err(str(ex))

    def _cart_remove(self):
        if not self.current_user:
            err("Please login first.")
            return
        sel = self.cart_tree.selection()
        if not sel:
            warn("Select an item first.")
            return
        pid = sel[0]
        cart = self.store._carts.get(self.current_user.user_id)
        try:
            cart.remove_product(pid)
            self._refresh_cart()
        except ECommerceError as ex:
            err(str(ex))

    def _cart_clear(self):
        if not self.current_user:
            err("Please login first.")
            return
        cart = self.store._carts.get(self.current_user.user_id)
        if not cart or cart.is_empty():
            warn("Cart is already empty.")
            return
        if confirm("Clear entire cart?"):
            cart.clear_cart()
            self._refresh_cart()

    def _place_order(self):
        if not self.current_user:
            err("Please login first.")
            return
        cart = self.store._carts.get(self.current_user.user_id)
        if not cart or cart.is_empty():
            err("Your cart is empty.")
            return

        address = self.current_user.address or ""
        address = ask_string("Shipping Address",
                             f"Confirm or enter shipping address:", self) or address
        if not address:
            err("Shipping address is required.")
            return

        from order import Order
        try:
            order_items = [item.to_dict() for item in cart.items]
            subtotal = cart.calculate_total()
            order = Order(user_id=self.current_user.user_id,
                          items=order_items, subtotal=subtotal,
                          shipping_address=address)
            for item in cart.items:
                prod = self.store._products.get(item.product_id)
                if prod:
                    prod.reduce_stock(item.quantity)
            self.store._orders[order.order_id] = order
            cart.clear_cart()
            self._refresh_cart()
            self._show_panel("orders")
            info(f"Order placed!\nID: {order.order_id}\nTotal: {format_currency(order.total_amount)}")
        except ECommerceError as ex:
            err(str(ex))

    # ── Wishlist Panel ────────────────────────────────────────────────────────
    def _build_wishlist_panel(self):
        p = self._panels["wishlist"]
        p.config(bg=BG)

        tk.Label(p, text="Wishlist", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(anchor="w", padx=20, pady=(18, 8))

        tf = tk.Frame(p, bg=BG)
        tf.pack(fill="both", expand=True, padx=20, pady=(0, 6))
        cols = ["Product ID", "Name", "Category", "Price", "Added On"]
        widths = [120, 200, 100, 100, 110]
        self.wishlist_tree = make_tree(tf, cols, widths, height=16)

        af = tk.Frame(p, bg=BG)
        af.pack(fill="x", padx=20, pady=(0, 14))
        styled_btn(af, "Move to Cart",      self._wishlist_to_cart,  accent=True, small=True).pack(side="left", padx=4)
        styled_btn(af, "Remove from Wishlist", self._wishlist_remove, danger=True, small=True).pack(side="left", padx=4)

    def _refresh_wishlist(self):
        tree = self.wishlist_tree
        for row in tree.get_children():
            tree.delete(row)
        if not self.current_user:
            return
        wl = self.store._wishlists.get(self.current_user.user_id)
        if not wl or wl.is_empty():
            return
        for item in sorted(wl.items, key=lambda x: x.added_at, reverse=True):
            tree.insert("", "end", iid=item.product_id,
                        values=(item.product_id, item.product_name,
                                item.category, format_currency(item.price),
                                item.added_at[:10]))

    def _wishlist_to_cart(self):
        if not self.current_user:
            err("Please login first.")
            return
        sel = self.wishlist_tree.selection()
        if not sel:
            warn("Select an item first.")
            return
        pid = sel[0]
        prod = self.store._products.get(pid)
        if not prod:
            err("Product not found in catalog.")
            return
        qty_str = ask_string("Move to Cart", f"Quantity (max {prod.stock}):", self)
        if not qty_str:
            return
        try:
            qty = int(qty_str)
        except ValueError:
            err("Please enter a valid number.")
            return
        wl = self.store._wishlists.get(self.current_user.user_id)
        cart = self.store._get_or_create_cart(self.current_user.user_id)
        try:
            wl.move_to_cart(pid, cart, prod, qty)
            self._refresh_wishlist()
            info("Moved to cart.")
        except ECommerceError as ex:
            err(str(ex))

    def _wishlist_remove(self):
        if not self.current_user:
            err("Please login first.")
            return
        sel = self.wishlist_tree.selection()
        if not sel:
            warn("Select an item first.")
            return
        pid = sel[0]
        wl = self.store._wishlists.get(self.current_user.user_id)
        try:
            wl.remove_product(pid)
            self._refresh_wishlist()
        except ECommerceError as ex:
            err(str(ex))

    # ── Orders Panel ──────────────────────────────────────────────────────────
    def _build_orders_panel(self):
        p = self._panels["orders"]
        p.config(bg=BG)

        tk.Label(p, text="My Orders", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(anchor="w", padx=20, pady=(18, 8))

        tf = tk.Frame(p, bg=BG)
        tf.pack(fill="both", expand=True, padx=20, pady=(0, 6))
        cols = ["Order ID", "Date", "Items", "Total", "Status"]
        widths = [130, 100, 60, 110, 90]
        self.orders_tree = make_tree(tf, cols, widths, height=12)
        self.orders_tree.bind("<ButtonRelease-1>", lambda e: self._show_order_detail())

        # Detail pane
        self.order_detail = tk.Text(p, height=8, bg=CARD, fg=FG,
                                    font=FONT_MONO, relief="flat",
                                    state="disabled", padx=10, pady=8)
        self.order_detail.pack(fill="x", padx=20, pady=(0, 6))

        af = tk.Frame(p, bg=BG)
        af.pack(fill="x", padx=20, pady=(0, 14))
        styled_btn(af, "Pay Order",    self._pay_order,    accent=True, small=True).pack(side="left", padx=4)
        styled_btn(af, "Cancel Order", self._cancel_order, danger=True, small=True).pack(side="left", padx=4)
        styled_btn(af, "Track Order",  self._track_order,  small=True).pack(side="left", padx=4)
        styled_btn(af, "Generate Invoice", self._gen_invoice, small=True).pack(side="left", padx=4)

    def _refresh_orders(self):
        tree = self.orders_tree
        for row in tree.get_children():
            tree.delete(row)
        if not self.current_user:
            return
        user_orders = [o for o in self.store._orders.values()
                       if o.user_id == self.current_user.user_id]
        for o in sorted(user_orders, key=lambda x: x.created_at, reverse=True):
            color = {"delivered": SUCCESS, "cancelled": ACCENT,
                     "shipped": WARNING}.get(o.status, FG)
            tree.insert("", "end", iid=o.order_id,
                        values=(o.order_id, o.created_at[:10],
                                o.item_count, format_currency(o.total_amount),
                                o.status.upper()),
                        tags=(o.status,))
        tree.tag_configure("delivered", foreground=SUCCESS)
        tree.tag_configure("cancelled", foreground=ACCENT)
        tree.tag_configure("shipped",   foreground=WARNING)

    def _selected_order(self):
        sel = self.orders_tree.selection()
        if not sel:
            warn("Select an order first.")
            return None
        return self.store._orders.get(sel[0])

    def _show_order_detail(self):
        order = None
        sel = self.orders_tree.selection()
        if sel:
            order = self.store._orders.get(sel[0])
        w = self.order_detail
        w.config(state="normal")
        w.delete("1.0", "end")
        if not order:
            w.config(state="disabled")
            return
        lines = [
            f"Order ID : {order.order_id}",
            f"Status   : {order.status.upper()}",
            f"Address  : {order.shipping_address}",
            f"Payment  : {order.payment_id or 'Not paid yet'}",
            f"Date     : {order.created_at[:19]}",
            "",
            f"{'Product':<24} {'Price':>10} {'Qty':>5} {'Subtotal':>12}",
            "─" * 56,
        ]
        for item in order.items:
            pname = item.get("product_name", "?")[:22]
            price = item.get("price", 0)
            qty   = item.get("quantity", 0)
            lines.append(f"{pname:<24} {format_currency(price):>10} {qty:>5} {format_currency(price*qty):>12}")
        lines += [
            "─" * 56,
            f"{'Subtotal:':>44} {format_currency(order.subtotal):>12}",
            f"{'Tax (18%):':>44} {format_currency(order.tax):>12}",
            f"{'TOTAL:':>44} {format_currency(order.total_amount):>12}",
        ]
        w.insert("1.0", "\n".join(lines))
        w.config(state="disabled")

    def _pay_order(self):
        if not self.current_user:
            err("Please login first.")
            return
        order = self._selected_order()
        if not order:
            return
        if order.status != "pending" or order.payment_id:
            err("This order is already paid or not in pending state.")
            return

        method = ask_choice("Payment Method", "Choose payment method:",
                            list(PAYMENT_METHOD_DISPLAY.values()), self)
        if not method:
            return
        method_key = next(k for k, v in PAYMENT_METHOD_DISPLAY.items() if v == method)

        card_ref = ""
        if method_key in ("credit_card", "debit_card"):
            card_ref = ask_string("Card Number", "Enter card number:", self) or ""
        elif method_key == "upi":
            card_ref = ask_string("UPI ID", "Enter UPI ID:", self) or ""
        elif method_key == "net_banking":
            card_ref = ask_string("Bank Reference", "Enter bank account reference:", self) or ""

        from payment import Payment
        try:
            payment = Payment(order_id=order.order_id, user_id=self.current_user.user_id,
                              amount=order.total_amount, payment_method=method_key,
                              card_number=card_ref)
            payment.process_payment()
            self.store._payments[payment.payment_id] = payment
            order.payment_id = payment.payment_id
            order.confirm_order()
            self._refresh_orders()
            self._show_order_detail()
            info(f"Payment successful!\nPayment ID: {payment.payment_id}\nAmount: {format_currency(payment.amount)}")
        except ECommerceError as ex:
            err(str(ex))

    def _cancel_order(self):
        if not self.current_user:
            err("Please login first.")
            return
        order = self._selected_order()
        if not order:
            return
        if order.status not in ("pending", "confirmed"):
            err(f"Cannot cancel a '{order.status}' order.")
            return
        if confirm(f"Cancel order {order.order_id}?"):
            try:
                order.cancel_order()
                # Restore stock
                for item in order.items:
                    prod = self.store._products.get(item.get("product_id", ""))
                    if prod:
                        prod.increase_stock(item.get("quantity", 0))
                # Refund if paid
                if order.payment_id and order.payment_id in self.store._payments:
                    try:
                        self.store._payments[order.payment_id].refund_payment()
                    except Exception:
                        pass
                self._refresh_orders()
                self._show_order_detail()
                info("Order cancelled.")
            except ECommerceError as ex:
                err(str(ex))

    def _track_order(self):
        order = self._selected_order()
        if not order:
            return
        status_flow = ["pending", "confirmed", "shipped", "delivered"]
        lines = [f"Order ID : {order.order_id}",
                 f"Status   : {order.status.upper()}", ""]
        if order.status == "cancelled":
            lines.append("[✗] Order has been CANCELLED")
        else:
            for i, stage in enumerate(status_flow):
                idx = status_flow.index(order.status) if order.status in status_flow else -1
                marker = "[●]" if i <= idx else "[ ]"
                lines.append(f"  {marker} {stage.capitalize()}")
                if i < len(status_flow) - 1:
                    lines.append(f"    {'│' if i < idx else '·'}")
        d = tk.Toplevel(self)
        d.title("Track Order")
        d.config(bg=PANEL)
        d.resizable(False, False)
        tk.Label(d, text="\n".join(lines), bg=PANEL, fg=FG,
                 font=FONT_MONO, justify="left").pack(padx=24, pady=20)
        styled_btn(d, "Close", d.destroy).pack(pady=(0, 14))

    def _gen_invoice(self):
        if not self.current_user:
            err("Please login first.")
            return
        order = self._selected_order()
        if not order:
            return
        if order.status not in ("confirmed", "shipped", "delivered") or not order.payment_id:
            err("Invoice can only be generated for confirmed/shipped/delivered paid orders.")
            return
        existing = [inv for inv in self.store._invoices.values()
                    if inv.order_id == order.order_id]
        if existing:
            self._show_invoice_window(existing[0])
            return
        payment = self.store._payments.get(order.payment_id)
        pay_method = payment.get_payment_method_display() if payment else "N/A"
        from invoice import Invoice
        try:
            inv = Invoice(order_id=order.order_id, user_id=self.current_user.user_id,
                          username=self.current_user.username,
                          items=order.items, subtotal=order.subtotal,
                          payment_method=pay_method, payment_id=order.payment_id,
                          shipping_address=order.shipping_address)
            self.store._invoices[inv.invoice_id] = inv
            self._refresh_invoices()
            self._show_invoice_window(inv)
        except ECommerceError as ex:
            err(str(ex))

    def _show_invoice_window(self, inv):
        d = tk.Toplevel(self)
        d.title(f"Invoice {inv.invoice_id}")
        d.config(bg=PANEL)
        txt = tk.Text(d, bg=CARD, fg=FG, font=FONT_MONO, width=70, height=28,
                      relief="flat", padx=10, pady=10)
        txt.pack(padx=16, pady=(16, 8))
        txt.insert("1.0", inv.generate_invoice())
        txt.config(state="disabled")

        def export():
            from utils import DataPersistenceError
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "reports", f"invoice_{inv.invoice_id}.txt")
            try:
                inv.export_invoice(path)
                info(f"Exported to:\n{path}")
            except Exception as ex:
                err(str(ex))

        bf = tk.Frame(d, bg=PANEL)
        bf.pack(pady=(0, 14))
        styled_btn(bf, "Export to File", export, small=True).pack(side="left", padx=6)
        styled_btn(bf, "Close",          d.destroy, small=True).pack(side="left", padx=6)

    # ── Invoices Panel ────────────────────────────────────────────────────────
    def _build_invoices_panel(self):
        p = self._panels["invoices"]
        p.config(bg=BG)

        tk.Label(p, text="My Invoices", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(anchor="w", padx=20, pady=(18, 8))

        tf = tk.Frame(p, bg=BG)
        tf.pack(fill="both", expand=True, padx=20, pady=(0, 6))
        cols = ["Invoice ID", "Order ID", "Total", "Date"]
        widths = [130, 130, 110, 110]
        self.invoices_tree = make_tree(tf, cols, widths, height=16)

        af = tk.Frame(p, bg=BG)
        af.pack(fill="x", padx=20, pady=(0, 14))
        styled_btn(af, "View Invoice",   self._view_selected_invoice, accent=True, small=True).pack(side="left", padx=4)

    def _refresh_invoices(self):
        tree = self.invoices_tree
        for row in tree.get_children():
            tree.delete(row)
        if not self.current_user:
            return
        for inv in self.store._invoices.values():
            if inv.user_id == self.current_user.user_id:
                tree.insert("", "end", iid=inv.invoice_id,
                            values=(inv.invoice_id, inv.order_id,
                                    format_currency(inv.total), inv.generated_at[:10]))

    def _view_selected_invoice(self):
        sel = self.invoices_tree.selection()
        if not sel:
            warn("Select an invoice first.")
            return
        inv = self.store._invoices.get(sel[0])
        if inv:
            self._show_invoice_window(inv)

    # ── Reports Panel (Admin) ─────────────────────────────────────────────────
    def _build_reports_panel(self):
        p = self._panels["reports"]
        p.config(bg=BG)

        tk.Label(p, text="Reports", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(anchor="w", padx=20, pady=(18, 8))

        stats_frame = tk.Frame(p, bg=BG)
        stats_frame.pack(fill="x", padx=20, pady=(0, 14))
        self.stats_labels = {}
        stat_keys = [("Total Orders", "total_orders"),
                     ("Revenue", "total_revenue"),
                     ("Avg Order", "avg_order"),
                     ("Products", "products"),
                     ("In Stock", "in_stock"),
                     ("Users", "users")]
        for i, (label, key) in enumerate(stat_keys):
            card = tk.Frame(stats_frame, bg=CARD, padx=16, pady=12)
            card.grid(row=0, column=i, padx=6, pady=4, sticky="ew")
            stats_frame.columnconfigure(i, weight=1)
            tk.Label(card, text=label, bg=CARD, fg=FG_DIM, font=FONT_SMALL).pack()
            lbl = tk.Label(card, text="—", bg=CARD, fg=ACCENT, font=FONT_HEAD)
            lbl.pack()
            self.stats_labels[key] = lbl

        af = tk.Frame(p, bg=BG)
        af.pack(fill="x", padx=20, pady=(0, 10))
        styled_btn(af, "Sales Report",     lambda: self._export_report("sales"), small=True).pack(side="left", padx=4)
        styled_btn(af, "Inventory Report", lambda: self._export_report("inventory"), small=True).pack(side="left", padx=4)
        styled_btn(af, "Order Report",     lambda: self._export_report("orders"), small=True).pack(side="left", padx=4)

        tf = tk.Frame(p, bg=BG)
        tf.pack(fill="both", expand=True, padx=20)
        cols = ["Order ID", "User", "Date", "Total", "Status"]
        widths = [130, 130, 100, 110, 90]
        self.reports_orders_tree = make_tree(tf, cols, widths, height=10)

    def _refresh_reports(self):
        if not self.current_user or not self.current_user.is_admin():
            return
        orders = list(self.store._orders.values())
        stats = Store.generate_sales_statistics(orders)
        products = list(self.store._products.values())
        in_stock = len([p for p in products if p.is_in_stock()])

        self.stats_labels["total_orders"].config(text=str(stats["total_orders"]))
        self.stats_labels["total_revenue"].config(text=format_currency(stats["total_revenue"]))
        self.stats_labels["avg_order"].config(text=format_currency(stats["average_order_value"]))
        self.stats_labels["products"].config(text=str(len(products)))
        self.stats_labels["in_stock"].config(text=str(in_stock))
        self.stats_labels["users"].config(text=str(len(self.store._users)))

        tree = self.reports_orders_tree
        for row in tree.get_children():
            tree.delete(row)
        for o in sorted(orders, key=lambda x: x.created_at, reverse=True):
            user = self.store._users.get(o.user_id)
            uname = user.username if user else o.user_id[:8]
            tree.insert("", "end",
                        values=(o.order_id, uname, o.created_at[:10],
                                format_currency(o.total_amount), o.status.upper()))

    def _export_report(self, report_type):
        try:
            if report_type == "sales":
                self.store.generate_sales_report()
            elif report_type == "inventory":
                self.store.generate_inventory_report()
            else:
                self.store.generate_order_report()
            info(f"{report_type.capitalize()} report exported to reports/ folder.")
        except Exception as ex:
            err(str(ex))

    # ── Manage Orders Panel (Admin) ───────────────────────────────────────────
    def _build_manage_orders_panel(self):
        p = self._panels["manage_orders"]
        p.config(bg=BG)

        tk.Label(p, text="Manage Orders", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(anchor="w", padx=20, pady=(18, 8))

        tf = tk.Frame(p, bg=BG)
        tf.pack(fill="both", expand=True, padx=20, pady=(0, 6))
        cols = ["Order ID", "User", "Date", "Total", "Status", "Payment"]
        widths = [130, 120, 100, 110, 90, 110]
        self.manage_tree = make_tree(tf, cols, widths, height=16)

        af = tk.Frame(p, bg=BG)
        af.pack(fill="x", padx=20, pady=(0, 14))
        for label, action in [
            ("Confirm",  "confirm"),
            ("Ship",     "ship"),
            ("Deliver",  "deliver"),
            ("Cancel",   "cancel"),
        ]:
            styled_btn(af, label,
                       lambda a=action: self._admin_update_order(a),
                       danger=(label == "Cancel"), small=True).pack(side="left", padx=4)

    def _refresh_manage_orders(self):
        if not self.current_user or not self.current_user.is_admin():
            return
        tree = self.manage_tree
        for row in tree.get_children():
            tree.delete(row)
        for o in sorted(self.store._orders.values(), key=lambda x: x.created_at, reverse=True):
            user = self.store._users.get(o.user_id)
            uname = user.username if user else o.user_id[:8]
            tree.insert("", "end", iid=o.order_id,
                        values=(o.order_id, uname, o.created_at[:10],
                                format_currency(o.total_amount),
                                o.status.upper(), o.payment_id or "Unpaid"))

    def _admin_update_order(self, action):
        if not self.current_user or not self.current_user.is_admin():
            err("Admin only.")
            return
        sel = self.manage_tree.selection()
        if not sel:
            warn("Select an order first.")
            return
        order = self.store._orders.get(sel[0])
        if not order:
            return
        try:
            if action == "confirm":
                order.confirm_order()
            elif action == "ship":
                order.ship_order()
            elif action == "deliver":
                order.deliver_order()
            elif action == "cancel":
                if confirm(f"Cancel order {order.order_id}?"):
                    order.cancel_order()
            self._refresh_manage_orders()
        except ECommerceError as ex:
            err(str(ex))

    # ── Save & Quit ───────────────────────────────────────────────────────────
    def _on_close(self):
        if confirm("Save data before exiting?"):
            self.store.save_data()
        self.destroy()


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = ShopEasyApp()
    app.mainloop()
