import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
import hashlib
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

# ==========================================================
# HOTEL MANAGEMENT SYSTEM - GRAPHICAL DESKTOP VERSION
# Keep this file in the same folder as hotel_logo.png.
# ==========================================================

DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "NEha$$2806"  # Replace with your MySQL root password
DB_NAME = "hotel_management"

NAVY = "#123B67"
BLUE = "#2477C8"
LIGHT_BLUE = "#EAF3FC"
WHITE = "#FFFFFF"
TEXT = "#243447"
MUTED = "#6B7C93"
BORDER = "#D9E4EF"
GREEN = "#16845B"
RED = "#C0392B"


def connect_database():
    server = mysql.connector.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASSWORD
    )
    cur = server.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    cur.close()
    server.close()
    return mysql.connector.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASSWORD,
        database=DB_NAME
    )


def setup_database():
    conn = connect_database()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            admin_id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(64) NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            phone VARCHAR(15),
            email VARCHAR(100),
            address VARCHAR(255)
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            room_no INT PRIMARY KEY,
            room_type VARCHAR(50) NOT NULL,
            price DECIMAL(10,2) NOT NULL,
            status VARCHAR(20) DEFAULT 'AVAILABLE'
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            booking_id INT AUTO_INCREMENT PRIMARY KEY,
            customer_id INT NOT NULL,
            room_no INT NOT NULL,
            check_in DATE NOT NULL,
            check_out DATE NOT NULL,
            status VARCHAR(20) DEFAULT 'BOOKED',
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (room_no) REFERENCES rooms(room_no)
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS billing (
            bill_id INT AUTO_INCREMENT PRIMARY KEY,
            booking_id INT NOT NULL UNIQUE,
            total_amount DECIMAL(10,2) NOT NULL,
            bill_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
        )
    """)
    default_hash = hashlib.sha256("admin123".encode()).hexdigest()
    cur.execute(
        "INSERT IGNORE INTO admin (username, password) VALUES (%s, %s)",
        ("admin", default_hash)
    )
    conn.commit()
    cur.close()
    return conn


class HotelApp:
    def __init__(self, root, conn):
        self.root = root
        self.conn = conn
        self.root.title("Hotel Management System")
        self.root.geometry("1180x740")
        self.root.minsize(980, 640)
        self.root.configure(bg=LIGHT_BLUE)
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview", rowheight=30, font=("Segoe UI", 10),
                             background=WHITE, fieldbackground=WHITE, foreground=TEXT)
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                             background=LIGHT_BLUE, foreground=NAVY, padding=8)
        self.style.map("Treeview", background=[("selected", "#D5E9FC")],
                       foreground=[("selected", NAVY)])
        self.style.configure("TCombobox", padding=7)
        self.login_screen()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def cursor(self):
        return self.conn.cursor(dictionary=True)

    def login_screen(self):
        self.clear()
        outer = tk.Frame(self.root, bg=LIGHT_BLUE)
        outer.pack(fill="both", expand=True)
        card = tk.Frame(outer, bg=WHITE, highlightbackground=BORDER,
                        highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=440, height=540)

        logo_path = Path(__file__).with_name("hotel_logo.png")
        if logo_path.exists():
            try:
                self.logo = tk.PhotoImage(file=str(logo_path))
                factor = max(1, self.logo.width() // 230)
                self.logo_small = self.logo.subsample(factor, factor)
                tk.Label(card, image=self.logo_small, bg=WHITE).pack(pady=(24, 4))
            except tk.TclError:
                tk.Label(card, text="☀  ≋  ≋", font=("Segoe UI", 30),
                         fg=BLUE, bg=WHITE).pack(pady=(30, 8))
        else:
            tk.Label(card, text="☀  ≋  ≋", font=("Segoe UI", 30),
                     fg=BLUE, bg=WHITE).pack(pady=(30, 8))

        tk.Label(card, text="HOTEL MANAGEMENT", font=("Segoe UI", 20, "bold"),
                 fg=NAVY, bg=WHITE).pack(pady=(8, 2))
        tk.Label(card, text="Welcome back. Sign in to continue.",
                 font=("Segoe UI", 10), fg=MUTED, bg=WHITE).pack(pady=(0, 24))

        form = tk.Frame(card, bg=WHITE)
        form.pack(fill="x", padx=48)
        tk.Label(form, text="USERNAME", font=("Segoe UI", 9, "bold"),
                 fg=TEXT, bg=WHITE).pack(anchor="w")
        self.username_entry = ttk.Entry(form, font=("Segoe UI", 11))
        self.username_entry.pack(fill="x", ipady=7, pady=(6, 18))
        tk.Label(form, text="PASSWORD", font=("Segoe UI", 9, "bold"),
                 fg=TEXT, bg=WHITE).pack(anchor="w")
        self.password_entry = ttk.Entry(form, show="•", font=("Segoe UI", 11))
        self.password_entry.pack(fill="x", ipady=7, pady=(6, 22))
        self.password_entry.bind("<Return>", lambda e: self.do_login())
        tk.Button(form, text="SIGN IN", command=self.do_login, bg=BLUE,
                  fg=WHITE, activebackground=NAVY, activeforeground=WHITE,
                  relief="flat", cursor="hand2", font=("Segoe UI", 11, "bold"),
                  pady=11).pack(fill="x")
        tk.Label(card, text="Default login: admin  |  admin123",
                 font=("Segoe UI", 9), fg=MUTED, bg=WHITE).pack(pady=18)
        self.username_entry.focus_set()

    def do_login(self):
        username = self.username_entry.get().strip()
        password = hashlib.sha256(self.password_entry.get().encode()).hexdigest()
        cur = self.cursor()
        cur.execute("SELECT admin_id FROM admin WHERE username=%s AND password=%s",
                    (username, password))
        result = cur.fetchone()
        cur.close()
        if result:
            self.dashboard()
        else:
            messagebox.showerror("Login failed", "Invalid username or password.")

    def dashboard(self):
        self.clear()
        shell = tk.Frame(self.root, bg=LIGHT_BLUE)
        shell.pack(fill="both", expand=True)
        sidebar = tk.Frame(shell, bg=NAVY, width=225)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="☀  ≋", font=("Segoe UI", 28, "bold"),
                 bg=NAVY, fg=WHITE).pack(pady=(28, 4))
        tk.Label(sidebar, text="BLUE HORIZON", font=("Segoe UI", 14, "bold"),
                 bg=NAVY, fg=WHITE).pack()
        tk.Label(sidebar, text="HOTEL MANAGEMENT", font=("Segoe UI", 8),
                 bg=NAVY, fg="#BBD7F1").pack(pady=(2, 28))

        for label, page in [
            ("Dashboard", self.show_dashboard),
            ("Customers", self.show_customers),
            ("Rooms", self.show_rooms),
            ("Bookings", self.show_bookings),
            ("Billing", self.show_billing),
        ]:
            tk.Button(sidebar, text="   " + label, command=page, anchor="w",
                      bg=NAVY, fg=WHITE, activebackground=BLUE,
                      activeforeground=WHITE, relief="flat", cursor="hand2",
                      font=("Segoe UI", 11), padx=18, pady=13).pack(fill="x", padx=10, pady=2)

        tk.Frame(sidebar, bg="#315779", height=1).pack(fill="x", padx=18, pady=18)
        tk.Button(sidebar, text="   Log out", command=self.login_screen,
                  anchor="w", bg=NAVY, fg="#D8E8F7", activebackground=BLUE,
                  activeforeground=WHITE, relief="flat", cursor="hand2",
                  font=("Segoe UI", 10), padx=18, pady=12).pack(fill="x", padx=10)

        self.content = tk.Frame(shell, bg=LIGHT_BLUE)
        self.content.pack(side="left", fill="both", expand=True)
        self.show_dashboard()

    def page_header(self, title, subtitle="Manage your hotel operations"):
        for w in self.content.winfo_children():
            w.destroy()
        header = tk.Frame(self.content, bg=LIGHT_BLUE)
        header.pack(fill="x", padx=30, pady=(26, 18))
        tk.Label(header, text=title, font=("Segoe UI", 23, "bold"),
                 fg=NAVY, bg=LIGHT_BLUE).pack(anchor="w")
        tk.Label(header, text=subtitle, font=("Segoe UI", 10),
                 fg=MUTED, bg=LIGHT_BLUE).pack(anchor="w", pady=(3, 0))

    def metric(self, parent, title, value, color):
        box = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        box.pack(side="left", fill="both", expand=True, padx=7, pady=5)
        tk.Label(box, text=title.upper(), font=("Segoe UI", 9, "bold"),
                 fg=MUTED, bg=WHITE).pack(anchor="w", padx=18, pady=(18, 4))
        tk.Label(box, text=str(value), font=("Segoe UI", 25, "bold"),
                 fg=color, bg=WHITE).pack(anchor="w", padx=18, pady=(0, 18))

    def count(self, table, where=""):
        cur = self.conn.cursor()
        cur.execute(f"SELECT COUNT(*) FROM {table} {where}")
        n = cur.fetchone()[0]
        cur.close()
        return n

    def show_dashboard(self):
        self.page_header("Dashboard", "A quick overview of your hotel")
        cards = tk.Frame(self.content, bg=LIGHT_BLUE)
        cards.pack(fill="x", padx=22)
        self.metric(cards, "Total customers", self.count("customers"), BLUE)
        self.metric(cards, "Total rooms", self.count("rooms"), NAVY)
        self.metric(cards, "Available rooms",
                    self.count("rooms", "WHERE status='AVAILABLE'"), GREEN)
        self.metric(cards, "Active bookings",
                    self.count("bookings", "WHERE status='BOOKED'"), "#D17A22")

        panel = tk.Frame(self.content, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        panel.pack(fill="both", expand=True, padx=30, pady=22)
        tk.Label(panel, text="Welcome to your hotel workspace",
                 font=("Segoe UI", 16, "bold"), fg=NAVY, bg=WHITE).pack(anchor="w", padx=22, pady=(22, 8))
        tk.Label(panel, text="Use the menu on the left to manage customers, rooms, reservations and bills.",
                 font=("Segoe UI", 11), fg=MUTED, bg=WHITE).pack(anchor="w", padx=22)
        tk.Label(panel, text="Tip: Add rooms and customers before creating a booking.",
                 font=("Segoe UI", 10), fg=BLUE, bg=WHITE).pack(anchor="w", padx=22, pady=18)

    def table_page(self, title, subtitle, columns, rows):
        self.page_header(title, subtitle)
        frame = tk.Frame(self.content, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=max(110, 780 // max(1, len(columns))), anchor="center")
        yscroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=yscroll.set)
        tree.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=12)
        yscroll.pack(side="right", fill="y", padx=(0, 12), pady=12)
        for row in rows:
            tree.insert("", "end", values=tuple(row.get(c, "") for c in columns))
        return tree

    def dialog(self, title, fields, on_save):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=WHITE)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        entries = {}
        body = tk.Frame(win, bg=WHITE)
        body.pack(padx=24, pady=20, fill="both", expand=True)
        for key, label in fields:
            tk.Label(body, text=label, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(8, 3))
            ent = ttk.Entry(body, width=42, font=("Segoe UI", 10))
            ent.pack(fill="x", ipady=5)
            entries[key] = ent
        def save():
            values = {k: e.get().strip() for k, e in entries.items()}
            if any(v == "" for v in values.values()):
                messagebox.showwarning("Missing details", "Please fill in all fields.", parent=win)
                return
            try:
                if on_save(values):
                    win.destroy()
            except Exception as exc:
                messagebox.showerror("Unable to save", str(exc), parent=win)
        tk.Button(body, text="SAVE", command=save, bg=BLUE, fg=WHITE,
                  relief="flat", font=("Segoe UI", 10, "bold"), padx=18, pady=9).pack(anchor="e", pady=(18, 0))

    def show_customers(self):
        cur = self.cursor()
        cur.execute("SELECT customer_id,name,phone,email,address FROM customers ORDER BY customer_id DESC")
        rows = cur.fetchall()
        cur.close()
        tree = self.table_page("Customers", "Add and review guest details",
                               ("customer_id","name","phone","email","address"), rows)
        bar = tk.Frame(self.content, bg=LIGHT_BLUE)
        bar.pack(fill="x", padx=30, pady=(0, 20))
        def add():
            def save(v):
                c = self.conn.cursor()
                c.execute("INSERT INTO customers (name,phone,email,address) VALUES (%s,%s,%s,%s)",
                          (v["name"],v["phone"],v["email"],v["address"]))
                self.conn.commit(); c.close(); self.show_customers(); return True
            self.dialog("Add customer", [("name","Full name"),("phone","Phone"),("email","Email"),("address","Address")], save)
        def delete():
            sel = tree.selection()
            if not sel: return messagebox.showinfo("Select customer","Select a customer row first.")
            cid = tree.item(sel[0],"values")[0]
            c = self.conn.cursor()
            c.execute("SELECT COUNT(*) FROM bookings WHERE customer_id=%s",(cid,))
            if c.fetchone()[0]:
                c.close(); return messagebox.showwarning("Cannot delete","This customer has booking records.")
            if messagebox.askyesno("Confirm","Delete selected customer?"):
                c.execute("DELETE FROM customers WHERE customer_id=%s",(cid,))
                self.conn.commit()
            c.close(); self.show_customers()
        tk.Button(bar,text="＋ Add customer",command=add,bg=BLUE,fg=WHITE,relief="flat",padx=15,pady=9).pack(side="left",padx=(0,8))
        tk.Button(bar,text="Delete selected",command=delete,bg=WHITE,fg=RED,relief="solid",bd=1,padx=15,pady=8).pack(side="left")

    def show_rooms(self):
        cur = self.cursor()
        cur.execute("SELECT room_no,room_type,price,status FROM rooms ORDER BY room_no")
        rows = cur.fetchall(); cur.close()
        tree = self.table_page("Rooms", "Manage room types, nightly rates and availability",
                               ("room_no","room_type","price","status"), rows)
        bar = tk.Frame(self.content, bg=LIGHT_BLUE); bar.pack(fill="x", padx=30, pady=(0,20))
        def add():
            def save(v):
                price = Decimal(v["price"])
                if price <= 0: raise ValueError("Price must be greater than zero.")
                c=self.conn.cursor()
                c.execute("INSERT INTO rooms (room_no,room_type,price,status) VALUES (%s,%s,%s,'AVAILABLE')",
                          (int(v["room_no"]),v["room_type"],price))
                self.conn.commit(); c.close(); self.show_rooms(); return True
            self.dialog("Add room",[("room_no","Room number"),("room_type","Room type"),("price","Price per night")],save)
        def delete():
            sel=tree.selection()
            if not sel: return messagebox.showinfo("Select room","Select a room row first.")
            room=tree.item(sel[0],"values")[0]
            c=self.conn.cursor(); c.execute("SELECT COUNT(*) FROM bookings WHERE room_no=%s",(room,))
            used=c.fetchone()[0]
            if used:
                c.close(); return messagebox.showwarning("Cannot delete","This room has booking records.")
            if messagebox.askyesno("Confirm","Delete selected room?"):
                c.execute("DELETE FROM rooms WHERE room_no=%s",(room,)); self.conn.commit()
            c.close(); self.show_rooms()
        tk.Button(bar,text="＋ Add room",command=add,bg=BLUE,fg=WHITE,relief="flat",padx=15,pady=9).pack(side="left",padx=(0,8))
        tk.Button(bar,text="Delete selected",command=delete,bg=WHITE,fg=RED,relief="solid",bd=1,padx=15,pady=8).pack(side="left")

    def show_bookings(self):
        cur=self.cursor()
        cur.execute("""SELECT b.booking_id,c.name,b.room_no,b.check_in,b.check_out,b.status
                       FROM bookings b JOIN customers c ON b.customer_id=c.customer_id
                       ORDER BY b.booking_id DESC""")
        rows=cur.fetchall(); cur.close()
        tree=self.table_page("Bookings","Create and review room reservations",
                             ("booking_id","name","room_no","check_in","check_out","status"),rows)
        bar=tk.Frame(self.content,bg=LIGHT_BLUE); bar.pack(fill="x",padx=30,pady=(0,20))
        def book():
            def save(v):
                checkin=datetime.strptime(v["check_in"],"%Y-%m-%d").date()
                checkout=datetime.strptime(v["check_out"],"%Y-%m-%d").date()
                if checkout <= checkin: raise ValueError("Check-out must be after check-in.")
                c=self.conn.cursor()
                c.execute("SELECT customer_id FROM customers WHERE customer_id=%s",(int(v["customer_id"]),))
                if not c.fetchone(): c.close(); raise ValueError("Customer ID not found.")
                c.execute("SELECT status FROM rooms WHERE room_no=%s",(int(v["room_no"]),))
                room=c.fetchone()
                if not room or room[0] != "AVAILABLE": c.close(); raise ValueError("Room not found or not available.")
                c.execute("""SELECT booking_id FROM bookings WHERE room_no=%s AND status='BOOKED'
                             AND check_in < %s AND check_out > %s""",
                          (int(v["room_no"]),checkout,checkin))
                if c.fetchone(): c.close(); raise ValueError("Room is already booked for those dates.")
                c.execute("INSERT INTO bookings (customer_id,room_no,check_in,check_out) VALUES (%s,%s,%s,%s)",
                          (int(v["customer_id"]),int(v["room_no"]),checkin,checkout))
                self.conn.commit(); c.close(); self.show_bookings(); return True
            self.dialog("Book a room",[("customer_id","Customer ID"),("room_no","Room number"),("check_in","Check-in (YYYY-MM-DD)"),("check_out","Check-out (YYYY-MM-DD)")],save)
        def cancel():
            sel=tree.selection()
            if not sel: return messagebox.showinfo("Select booking","Select a booking row first.")
            bid=tree.item(sel[0],"values")[0]
            if messagebox.askyesno("Cancel booking",f"Cancel booking #{bid}?"):
                c=self.conn.cursor()
                c.execute("UPDATE bookings SET status='CANCELLED' WHERE booking_id=%s",(bid,))
                self.conn.commit(); c.close(); self.show_bookings()
        tk.Button(bar,text="＋ New booking",command=book,bg=BLUE,fg=WHITE,relief="flat",padx=15,pady=9).pack(side="left",padx=(0,8))
        tk.Button(bar,text="Cancel selected",command=cancel,bg=WHITE,fg=RED,relief="solid",bd=1,padx=15,pady=8).pack(side="left")

    def show_billing(self):
        cur=self.cursor()
        cur.execute("""SELECT bi.bill_id,bi.booking_id,c.name,bi.total_amount,bi.bill_date
                       FROM billing bi JOIN bookings b ON bi.booking_id=b.booking_id
                       JOIN customers c ON b.customer_id=c.customer_id ORDER BY bi.bill_id DESC""")
        rows=cur.fetchall(); cur.close()
        tree=self.table_page("Billing","Generate and review booking bills",
                             ("bill_id","booking_id","name","total_amount","bill_date"),rows)
        bar=tk.Frame(self.content,bg=LIGHT_BLUE); bar.pack(fill="x",padx=30,pady=(0,20))
        def generate():
            def save(v):
                bid=int(v["booking_id"]); c=self.conn.cursor(dictionary=True)
                c.execute("""SELECT b.booking_id,b.check_in,b.check_out,r.price,c.name
                             FROM bookings b JOIN rooms r ON b.room_no=r.room_no
                             JOIN customers c ON b.customer_id=c.customer_id
                             WHERE b.booking_id=%s AND b.status='BOOKED'""",(bid,))
                b=c.fetchone()
                if not b: c.close(); raise ValueError("Active booking not found.")
                c.execute("SELECT bill_id FROM billing WHERE booking_id=%s",(bid,))
                if c.fetchone(): c.close(); raise ValueError("A bill already exists for this booking.")
                nights=(b["check_out"]-b["check_in"]).days
                total=Decimal(nights)*Decimal(str(b["price"]))
                c.execute("INSERT INTO billing (booking_id,total_amount) VALUES (%s,%s)",(bid,total))
                self.conn.commit(); c.close()
                messagebox.showinfo("Bill generated",f"Customer: {b['name']}\\nNights: {nights}\\nTotal: Rs. {total}")
                self.show_billing(); return True
            self.dialog("Generate bill",[("booking_id","Booking ID")],save)
        tk.Button(bar,text="＋ Generate bill",command=generate,bg=BLUE,fg=WHITE,relief="flat",padx=15,pady=9).pack(side="left")

    def close(self):
        try: self.conn.close()
        finally: self.root.destroy()


if __name__ == "__main__":
    try:
        database = setup_database()
    except mysql.connector.Error as err:
        temp = tk.Tk()
        temp.withdraw()
        messagebox.showerror("Database connection failed",
            "Could not connect to MySQL. Check DB_PASSWORD, and make sure MySQL Server is running.\\n\\n" + str(err))
        temp.destroy()
        raise SystemExit(1)

    root = tk.Tk()
    app = HotelApp(root, database)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
