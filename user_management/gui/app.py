"""
Main GUI Application - Advanced User Management System
Built with Tkinter + MongoDB
"""
import tkinter as tk
from tkinter import ttk, messagebox, font
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_connection import DatabaseConnection
from database.user_operations import UserOperations
from utils.validators import validate_all_fields


# ─── Color Palette ────────────────────────────────────────────────────────────
BG_DARK      = "#0D1117"
BG_CARD      = "#161B22"
BG_INPUT     = "#21262D"
ACCENT_BLUE  = "#58A6FF"
ACCENT_GREEN = "#3FB950"
ACCENT_RED   = "#F85149"
ACCENT_AMBER = "#D29922"
TEXT_PRIMARY = "#E6EDF3"
TEXT_MUTED   = "#8B949E"
BORDER       = "#30363D"
ROW_EVEN     = "#1C2128"
ROW_ODD      = "#161B22"
ROW_SELECT   = "#1F3B5E"
# ──────────────────────────────────────────────────────────────────────────────


class UserManagementApp:
    def __init__(self, root):
        self.root = root
        self.root.title("User Management System")
        self.root.geometry("1200x750")
        self.root.minsize(900, 600)
        self.root.configure(bg=BG_DARK)

        self.db_conn = DatabaseConnection.get_instance()
        self.user_ops = None
        self.selected_user_id = None
        self.all_users = []

        self._setup_styles()
        self._build_ui()
        self._connect_db()

    # ── Styles ──────────────────────────────────────────────────────────────
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Dark.TFrame",       background=BG_DARK)
        style.configure("Card.TFrame",       background=BG_CARD)
        style.configure("Input.TFrame",      background=BG_INPUT)

        style.configure("Title.TLabel",      background=BG_DARK,  foreground=TEXT_PRIMARY,
                        font=("Consolas", 20, "bold"))
        style.configure("Sub.TLabel",        background=BG_DARK,  foreground=TEXT_MUTED,
                        font=("Consolas", 10))
        style.configure("Card.TLabel",       background=BG_CARD,  foreground=TEXT_PRIMARY,
                        font=("Consolas", 10))
        style.configure("Field.TLabel",      background=BG_CARD,  foreground=TEXT_MUTED,
                        font=("Consolas", 9))
        style.configure("Error.TLabel",      background=BG_CARD,  foreground=ACCENT_RED,
                        font=("Consolas", 8))
        style.configure("Status.TLabel",     background=BG_DARK,  foreground=TEXT_MUTED,
                        font=("Consolas", 9))

        style.configure("Treeview",
                        background=BG_CARD, foreground=TEXT_PRIMARY,
                        fieldbackground=BG_CARD, rowheight=32,
                        font=("Consolas", 9), borderwidth=0)
        style.configure("Treeview.Heading",
                        background=BG_INPUT, foreground=ACCENT_BLUE,
                        font=("Consolas", 9, "bold"), relief="flat")
        style.map("Treeview",
                  background=[("selected", ROW_SELECT)],
                  foreground=[("selected", TEXT_PRIMARY)])
        style.map("Treeview.Heading", background=[("active", BG_INPUT)])

        style.configure("Vertical.TScrollbar",
                        background=BG_INPUT, troughcolor=BG_DARK,
                        arrowcolor=TEXT_MUTED, borderwidth=0)

    # ── UI Build ────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Header
        header = tk.Frame(self.root, bg=BG_DARK, pady=16)
        header.pack(fill="x", padx=24)

        tk.Label(header, text="◈ USER MANAGEMENT SYSTEM",
                 bg=BG_DARK, fg=ACCENT_BLUE,
                 font=("Consolas", 18, "bold")).pack(side="left")

        self.status_var = tk.StringVar(value="● Connecting...")
        self.status_lbl = tk.Label(header, textvariable=self.status_var,
                                   bg=BG_DARK, fg=ACCENT_AMBER,
                                   font=("Consolas", 9))
        self.status_lbl.pack(side="right", padx=4)

        # Separator
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x", padx=24)

        # Main layout
        main = tk.Frame(self.root, bg=BG_DARK)
        main.pack(fill="both", expand=True, padx=24, pady=16)

        # Left panel - form
        self._build_form_panel(main)

        # Right panel - table
        self._build_table_panel(main)

    def _build_form_panel(self, parent):
        left = tk.Frame(parent, bg=BG_CARD, bd=0,
                        highlightthickness=1, highlightbackground=BORDER)
        left.pack(side="left", fill="y", padx=(0, 12), ipadx=16, ipady=16)
        left.pack_propagate(False)
        left.configure(width=320)

        # Title
        tk.Label(left, text="USER DETAILS", bg=BG_CARD, fg=ACCENT_BLUE,
                 font=("Consolas", 11, "bold")).pack(anchor="w", padx=16, pady=(12, 4))
        tk.Frame(left, bg=BORDER, height=1).pack(fill="x", padx=16, pady=4)

        # Fields
        fields_frame = tk.Frame(left, bg=BG_CARD)
        fields_frame.pack(fill="x", padx=16, pady=8)

        self.entries = {}
        self.error_labels = {}

        field_defs = [
            ("first_name",   "First Name",    "e.g. Ahmed"),
            ("last_name",    "Last Name",     "e.g. Benali"),
            ("birth_date",   "Birth Date",    "YYYY-MM-DD"),
            ("birth_place",  "Birth Place",   "e.g. Algiers"),
            ("phone_number", "Phone Number",  "e.g. +213555123456"),
        ]

        for key, label, placeholder in field_defs:
            tk.Label(fields_frame, text=label.upper(), bg=BG_CARD, fg=TEXT_MUTED,
                     font=("Consolas", 8)).pack(anchor="w", pady=(8, 2))

            entry_frame = tk.Frame(fields_frame, bg=BG_INPUT,
                                   highlightthickness=1, highlightbackground=BORDER)
            entry_frame.pack(fill="x")

            entry = tk.Entry(entry_frame, bg=BG_INPUT, fg=TEXT_PRIMARY,
                             insertbackground=ACCENT_BLUE, relief="flat",
                             font=("Consolas", 10), bd=6)
            entry.pack(fill="x")
            entry.bind("<FocusIn>",  lambda e, ef=entry_frame: ef.configure(highlightbackground=ACCENT_BLUE))
            entry.bind("<FocusOut>", lambda e, ef=entry_frame: ef.configure(highlightbackground=BORDER))

            # Placeholder
            entry.insert(0, placeholder)
            entry.configure(fg=TEXT_MUTED)
            entry.bind("<FocusIn>",  lambda e, ent=entry, ph=placeholder: self._on_focus_in(e, ent, ph))
            entry.bind("<FocusOut>", lambda e, ent=entry, ph=placeholder: self._on_focus_out(e, ent, ph))

            self.entries[key] = entry

            err = tk.Label(fields_frame, text="", bg=BG_CARD, fg=ACCENT_RED,
                           font=("Consolas", 8))
            err.pack(anchor="w")
            self.error_labels[key] = err

        # Buttons
        btn_frame = tk.Frame(left, bg=BG_CARD)
        btn_frame.pack(fill="x", padx=16, pady=12)

        self._btn(btn_frame, "＋  ADD USER",    ACCENT_GREEN, self._add_user   ).pack(fill="x", pady=3)
        self._btn(btn_frame, "✎  UPDATE USER", ACCENT_BLUE,  self._update_user).pack(fill="x", pady=3)
        self._btn(btn_frame, "✕  CLEAR FORM",  TEXT_MUTED,   self._clear_form ).pack(fill="x", pady=3)

    def _build_table_panel(self, parent):
        right = tk.Frame(parent, bg=BG_DARK)
        right.pack(side="left", fill="both", expand=True)

        # Search bar
        search_frame = tk.Frame(right, bg=BG_INPUT,
                                highlightthickness=1, highlightbackground=BORDER)
        search_frame.pack(fill="x", pady=(0, 10))

        tk.Label(search_frame, text="⌕", bg=BG_INPUT, fg=TEXT_MUTED,
                 font=("Consolas", 14)).pack(side="left", padx=8)

        self.search_var = tk.StringVar()
        self.search_var.trace("w", self._on_search_change)
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                bg=BG_INPUT, fg=TEXT_PRIMARY,
                                insertbackground=ACCENT_BLUE,
                                relief="flat", font=("Consolas", 11), bd=6)
        search_entry.pack(side="left", fill="x", expand=True)

        tk.Label(search_frame, text="SEARCH ALL FIELDS", bg=BG_INPUT, fg=TEXT_MUTED,
                 font=("Consolas", 8)).pack(side="right", padx=10)

        # Table
        table_frame = tk.Frame(right, bg=BG_CARD,
                               highlightthickness=1, highlightbackground=BORDER)
        table_frame.pack(fill="both", expand=True)

        cols = ("first_name", "last_name", "birth_date", "birth_place", "phone_number")
        col_labels = ("First Name", "Last Name", "Birth Date", "Birth Place", "Phone Number")

        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings",
                                 selectmode="browse")

        for col, lbl in zip(cols, col_labels):
            self.tree.heading(col, text=lbl, anchor="w")
            self.tree.column(col, width=160, anchor="w", minwidth=100)

        self.tree.tag_configure("even", background=ROW_EVEN)
        self.tree.tag_configure("odd",  background=ROW_ODD)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical",
                                  command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

        # Bottom bar
        bottom = tk.Frame(right, bg=BG_DARK)
        bottom.pack(fill="x", pady=(10, 0))

        self._btn(bottom, "⟳  REFRESH", ACCENT_AMBER, self._load_users, small=True).pack(side="left")
        self._btn(bottom, "🗑  DELETE",  ACCENT_RED,   self._delete_user, small=True).pack(side="left", padx=6)

        self.count_var = tk.StringVar(value="0 users")
        tk.Label(bottom, textvariable=self.count_var, bg=BG_DARK, fg=TEXT_MUTED,
                 font=("Consolas", 9)).pack(side="right")

    # ── Helpers ─────────────────────────────────────────────────────────────
    def _btn(self, parent, text, color, command, small=False):
        size = 9 if small else 10
        b = tk.Button(parent, text=text, command=command,
                      bg=BG_INPUT, fg=color, activebackground=BORDER,
                      activeforeground=color, relief="flat", cursor="hand2",
                      font=("Consolas", size, "bold"),
                      padx=10, pady=6 if not small else 4,
                      highlightthickness=1, highlightbackground=color)
        b.bind("<Enter>", lambda e: b.configure(bg=BORDER))
        b.bind("<Leave>", lambda e: b.configure(bg=BG_INPUT))
        return b

    def _on_focus_in(self, event, entry, placeholder):
        if entry.get() == placeholder:
            entry.delete(0, "end")
            entry.configure(fg=TEXT_PRIMARY)
        event.widget.master.configure(highlightbackground=ACCENT_BLUE)

    def _on_focus_out(self, event, entry, placeholder):
        if not entry.get():
            entry.insert(0, placeholder)
            entry.configure(fg=TEXT_MUTED)
        event.widget.master.configure(highlightbackground=BORDER)

    def _get_entry_value(self, key):
        """Get entry value, returning empty string if it's a placeholder."""
        placeholders = {
            "first_name":   "e.g. Ahmed",
            "last_name":    "e.g. Benali",
            "birth_date":   "YYYY-MM-DD",
            "birth_place":  "e.g. Algiers",
            "phone_number": "e.g. +213555123456",
        }
        val = self.entries[key].get().strip()
        return "" if val == placeholders.get(key, "") else val

    def _set_status(self, text, color=TEXT_MUTED):
        self.status_var.set(text)
        self.status_lbl.configure(fg=color)

    def _clear_errors(self):
        for lbl in self.error_labels.values():
            lbl.configure(text="")

    def _show_errors(self, errors):
        for key, lbl in self.error_labels.items():
            lbl.configure(text=errors.get(key, ""))

    def _clear_form(self):
        placeholders = {
            "first_name":   "e.g. Ahmed",
            "last_name":    "e.g. Benali",
            "birth_date":   "YYYY-MM-DD",
            "birth_place":  "e.g. Algiers",
            "phone_number": "e.g. +213555123456",
        }
        for key, entry in self.entries.items():
            entry.delete(0, "end")
            entry.insert(0, placeholders[key])
            entry.configure(fg=TEXT_MUTED)
        self._clear_errors()
        self.selected_user_id = None
        self._set_status("● Form cleared", TEXT_MUTED)

    # ── DB Connection ────────────────────────────────────────────────────────
    def _connect_db(self):
        success, msg = self.db_conn.connect()
        if success:
            collection = self.db_conn.get_collection("users")
            self.user_ops = UserOperations(collection)
            self._set_status("● MongoDB Connected", ACCENT_GREEN)
            self._load_users()
        else:
            self._set_status("● DB Disconnected", ACCENT_RED)
            messagebox.showerror("Database Error",
                                 f"{msg}\n\nMake sure MongoDB is running on localhost:27017.")

    # ── CRUD Operations ──────────────────────────────────────────────────────
    def _load_users(self):
        if not self.user_ops:
            return
        success, result = self.user_ops.get_all_users()
        if success:
            self.all_users = result
            self._populate_table(result)
        else:
            messagebox.showerror("Error", result)

    def _populate_table(self, users):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for i, user in enumerate(users):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", iid=str(user["_id"]),
                             values=(
                                 user.get("first_name", ""),
                                 user.get("last_name", ""),
                                 user.get("birth_date", ""),
                                 user.get("birth_place", ""),
                                 user.get("phone_number", ""),
                             ), tags=(tag,))
        self.count_var.set(f"{len(users)} user{'s' if len(users) != 1 else ''}")

    def _on_search_change(self, *args):
        query = self.search_var.get().strip()
        if not query:
            self._populate_table(self.all_users)
            return
        if not self.user_ops:
            return
        success, result = self.user_ops.search_users(query)
        if success:
            self._populate_table(result)

    def _on_row_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        user_id = selected[0]
        self.selected_user_id = user_id

        # Find the user data
        user = next((u for u in self.all_users if str(u["_id"]) == user_id), None)
        if not user:
            # Search result mode - fetch by id
            success, users = self.user_ops.get_all_users()
            if success:
                user = next((u for u in users if str(u["_id"]) == user_id), None)

        if user:
            fields = ["first_name", "last_name", "birth_date", "birth_place", "phone_number"]
            for key in fields:
                entry = self.entries[key]
                entry.delete(0, "end")
                entry.insert(0, user.get(key, ""))
                entry.configure(fg=TEXT_PRIMARY)
            self._clear_errors()

    def _add_user(self):
        if not self.user_ops:
            messagebox.showerror("Error", "Not connected to database.")
            return

        data = {k: self._get_entry_value(k) for k in self.entries}
        valid, errors = validate_all_fields(
            data["first_name"], data["last_name"],
            data["birth_date"], data["birth_place"], data["phone_number"]
        )

        if not valid:
            self._show_errors(errors)
            return

        self._clear_errors()
        success, msg = self.user_ops.add_user(data)
        if success:
            self._set_status(f"● {msg}", ACCENT_GREEN)
            self._clear_form()
            self._load_users()
            messagebox.showinfo("Success", msg)
        else:
            self._set_status(f"● {msg}", ACCENT_RED)
            messagebox.showerror("Error", msg)

    def _update_user(self):
        if not self.user_ops:
            messagebox.showerror("Error", "Not connected to database.")
            return
        if not self.selected_user_id:
            messagebox.showwarning("Warning", "Please select a user from the table first.")
            return

        data = {k: self._get_entry_value(k) for k in self.entries}
        valid, errors = validate_all_fields(
            data["first_name"], data["last_name"],
            data["birth_date"], data["birth_place"], data["phone_number"]
        )

        if not valid:
            self._show_errors(errors)
            return

        self._clear_errors()
        success, msg = self.user_ops.update_user(self.selected_user_id, data)
        if success:
            self._set_status(f"● {msg}", ACCENT_GREEN)
            self._load_users()
            messagebox.showinfo("Success", msg)
        else:
            self._set_status(f"● {msg}", ACCENT_RED)
            messagebox.showerror("Error", msg)

    def _delete_user(self):
        if not self.user_ops:
            messagebox.showerror("Error", "Not connected to database.")
            return
        if not self.selected_user_id:
            messagebox.showwarning("Warning", "Please select a user from the table first.")
            return

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            "Are you sure you want to delete this user?\nThis action cannot be undone.",
            icon="warning"
        )
        if not confirm:
            return

        success, msg = self.user_ops.delete_user(self.selected_user_id)
        if success:
            self._set_status(f"● {msg}", ACCENT_GREEN)
            self._clear_form()
            self._load_users()
        else:
            self._set_status(f"● {msg}", ACCENT_RED)
            messagebox.showerror("Error", msg)


# ── Entry Point ──────────────────────────────────────────────────────────────
def main():
    root = tk.Tk()
    app = UserManagementApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
