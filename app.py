import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
from datetime import date, datetime
from typing import Self

from database import get_connection, initialize_database

BG = "#f2f7ff"
PRIMARY = "#104b91"
DARK_BLUE = "#083b78"
ACCENT = "#f5c842"
GREEN = "#15965c"
RED = "#d9364f"

class CharityTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Charity NGO Donation & Beneficiary Welfare Tracker")
        # Start within the available screen area and center the window.
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(1400, max(980, screen_w - 30))
        win_h = min(900, max(650, screen_h - 60))
        pos_x = max(0, (screen_w - win_w) // 2)
        pos_y = max(0, (screen_h - win_h) // 2)
        self.root.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self.root.minsize(1100, 750)
        self.root.geometry("1100x750")
        self.root.configure(bg=BG)
        initialize_database()
        self.selected_donor_id = None
        self.selected_cause_id = None
        self.selected_donation_id = None
        self.build_style()
        self.build_header()
        self.build_tabs()
        self.refresh_all()

    def build_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground="#172b4d", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 9, "bold"), padding=(12, 8),
                        background="#e6edf7", foreground="#12345a", borderwidth=0)
        style.map("TButton", background=[("active", "#d4e4fa"), ("pressed", "#c3d9f5")])
        style.configure("Add.TButton", background=GREEN, foreground="white",
                        font=("Segoe UI", 9, "bold"), padding=(12, 8))
        style.map("Add.TButton", background=[("active", "#107b4b")])
        style.configure("Update.TButton", background="#1477c9", foreground="white",
                        font=("Segoe UI", 9, "bold"), padding=(12, 8))
        style.map("Update.TButton", background=[("active", "#0c5fa5")])
        style.configure("Delete.TButton", background=RED, foreground="white",
                        font=("Segoe UI", 9, "bold"), padding=(12, 8))
        style.map("Delete.TButton", background=[("active", "#b9273d")])
        style.configure("Primary.TButton", background="#1477c9", foreground="white",
                        font=("Segoe UI", 9, "bold"), padding=(12, 8))
        style.map("Primary.TButton", background=[("active", "#0c5fa5")])
        style.configure("Treeview", rowheight=31, font=("Segoe UI", 10),
                        background="white", fieldbackground="white", foreground="#172b4d")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background=PRIMARY, foreground="white", padding=9)
        style.map("Treeview.Heading", background=[("active", DARK_BLUE)])
        style.map("Treeview", background=[("selected", "#cfe4ff")],
                  foreground=[("selected", "#102e50")])
        style.configure("TLabelframe", background=BG, bordercolor="#9fc5f4", relief="solid")
        style.configure("TLabelframe.Label", background=BG, foreground=PRIMARY,
                        font=("Segoe UI", 11, "bold"))
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"),
                        padding=(18, 11), background="#e3ebf7")
        style.map("TNotebook.Tab", background=[("selected", "#d5e8ff"), ("active", "#c6ddf8")],
                  foreground=[("selected", DARK_BLUE)])
        style.configure("TEntry", padding=6)
        style.configure("TCombobox", padding=6)

    def build_header(self):
        """Display the branded NGO banner image included beside app.py."""
        banner_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ngo_header.png")
        header = tk.Frame(self.root, bg=PRIMARY, height=108)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        try:
            self.header_image = tk.PhotoImage(file=banner_path)
            tk.Label(header, image=self.header_image, bd=0, bg=PRIMARY).pack(fill="both", expand=True)
        except (tk.TclError, OSError):
            tk.Label(header,
                     text="🤝  CHARITY NGO DONATION & BENEFICIARY WELFARE TRACKER\n"
                          "Manage donors  •  Causes  •  Donations  •  80G receipts",
                     bg=PRIMARY, fg="white", font=("Segoe UI", 16, "bold"),
                     justify="center").pack(fill="both", expand=True)

    def build_tabs(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=(10, 0))
        self.donor_tab = ttk.Frame(self.notebook, padding=12)
        self.cause_tab = ttk.Frame(self.notebook, padding=12)
        self.donation_tab = ttk.Frame(self.notebook, padding=12)
        self.ledger_tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(self.donor_tab, text="⌂  Donors")
        self.notebook.add(self.cause_tab, text="♥  Causes")
        self.notebook.add(self.donation_tab, text="🎁  Donations")
        self.notebook.add(self.ledger_tab, text="▤  Contribution Ledger")
        self.build_donor_tab()
        self.build_cause_tab()
        self.build_donation_tab()
        self.build_ledger_tab()

        
       

    def make_tree(self, parent, columns, headings):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True, pady=(10, 0))
        tree = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
        for col, heading in zip(columns, headings):
          tree.heading(col, text=heading)

          if col == "id":
           tree.column(col, width=90, minwidth=90, anchor="center", stretch=False)
        else:
         tree.column(col, width=130, minwidth=100, anchor="center", stretch=True)
        ybar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        xbar = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        tree.grid(row=0, column=0, sticky="nsew")
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        return tree

    def field(self, parent, label, variable, row, col, width=24):
        field_icons = {
            "Full Name *": "👤", "PAN Number *": "▣", "Email": "✉",
            "Phone *": "☎", "City *": "📍", "Target Amount (₹) *": "₹",
            "Raised Amount (₹)": "₹", "Amount (₹) *": "₹",
            "Date (YYYY-MM-DD) *": "▦"
        }
        ttk.Label(parent, text=f"{field_icons.get(label, '•')}  {label}").grid(
            row=row, column=col, sticky="w", padx=6, pady=5
        )
        entry = ttk.Entry(parent, textvariable=variable, width=width)
        entry.grid(row=row, column=col+1, sticky="ew", padx=6, pady=5)
        return entry

    def action_buttons(self, parent, actions, row=3):
        bar = ttk.Frame(parent)
        bar.grid(row=row, column=0, columnspan=6, sticky="w", padx=4, pady=8)
        for text, command in actions:
            if text.startswith("Add"):
                button_style = "Add.TButton"
            elif text.startswith("Update"):
                button_style = "Update.TButton"
            elif text.startswith("Delete"):
                button_style = "Delete.TButton"
            else:
                button_style = "TButton"
            ttk.Button(bar, text=text, command=command, style=button_style).pack(
                side="left", padx=4
            )
        return bar

    # ---------------- DONORS ----------------
    def build_donor_tab(self):
        box = ttk.LabelFrame(self.donor_tab, text="  👥  Donor Details  ", padding=10)
        box.pack(fill="x")
        self.d_name = tk.StringVar()
        self.d_pan = tk.StringVar()
        self.d_email = tk.StringVar()
        self.d_phone = tk.StringVar()
        self.d_city = tk.StringVar()
        self.field(box, "Full Name *", self.d_name, 0, 0)
        self.field(box, "PAN Number *", self.d_pan, 0, 2)
        self.field(box, "Email", self.d_email, 1, 0)
        self.field(box, "Phone *", self.d_phone, 1, 2)
        self.field(box, "City *", self.d_city, 2, 0)
        self.action_buttons(box, [("Add Donor", self.add_donor),
                                  ("Update Selected", self.update_donor),
                                  ("Delete Selected", self.delete_donor),
                                  ("Clear", self.clear_donor)], row=3)
        search = ttk.Frame(self.donor_tab)
        search.pack(fill="x", pady=(10, 0))
        self.d_search = tk.StringVar()
        ttk.Label(search, text="Search donor (name / PAN / city):").pack(side="left")
        ttk.Entry(search, textvariable=self.d_search, width=28).pack(side="left", padx=6)
        ttk.Button(search, text="⌕  Search", command=self.search_donors, style="Primary.TButton").pack(side="left")
        ttk.Button(search, text="Show All", command=self.load_donors).pack(side="left", padx=5)
        self.d_tree = self.make_tree(self.donor_tab,
            ("id", "name", "pan", "email", "phone", "city"),
            ("Donor ID", "Name", "PAN Number", "Email", "Phone", "City"))
        self.d_tree.bind("<<TreeviewSelect>>", self.on_donor_select)

    def donor_values(self):
        values = [self.d_name.get().strip(), self.d_pan.get().strip().upper(),
                  self.d_email.get().strip(), self.d_phone.get().strip(), self.d_city.get().strip()]
        if not values[0] or not values[1] or not values[3] or not values[4]:
            raise ValueError("Please fill Name, PAN Number, Phone and City.")
        if not values[3].isdigit() or len(values[3]) < 10:
            raise ValueError("Enter a valid phone number (at least 10 digits).")
        if values[2] and ("@" not in values[2] or "." not in values[2]):
            raise ValueError("Enter a valid email address.")
        return values

    def add_donor(self):
        try:
            v = self.donor_values()
            with get_connection() as conn:
                conn.execute("INSERT INTO donors(name,pan_number,email,phone,city) VALUES(?,?,?,?,?)", v)
                conn.commit()
            messagebox.showinfo("Success", "Donor added successfully.")
            self.clear_donor(); self.load_donors(); self.refresh_donor_choices()
        except ValueError as e:
            messagebox.showwarning("Input Validation", str(e))
        except sqlite3.IntegrityError:
            messagebox.showerror("Database Error", "This PAN number already exists.")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def update_donor(self):
        if not self.selected_donor_id:
            messagebox.showwarning("Select Record", "Select a donor from the table first."); return
        try:
            v = self.donor_values()
            with get_connection() as conn:
                conn.execute("""UPDATE donors SET name=?,pan_number=?,email=?,phone=?,city=?
                                WHERE donor_id=?""", (*v, self.selected_donor_id))
                conn.commit()
            messagebox.showinfo("Success", "Donor updated.")
            self.clear_donor(); self.load_donors(); self.refresh_donor_choices()
        except ValueError as e:
            messagebox.showwarning("Input Validation", str(e))
        except sqlite3.IntegrityError:
            messagebox.showerror("Database Error", "That PAN number is already registered.")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def delete_donor(self):
        if not self.selected_donor_id:
            messagebox.showwarning("Select Record", "Select a donor first."); return
        if not messagebox.askyesno("Confirm Delete", "Delete this donor?"): return
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM donors WHERE donor_id=?", (self.selected_donor_id,))
                conn.commit()
            messagebox.showinfo("Success", "Donor deleted.")
            self.clear_donor(); self.load_donors(); self.refresh_donor_choices()
        except sqlite3.IntegrityError:
            messagebox.showerror("Cannot Delete", "This donor has donations. Delete those donations first.")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def clear_donor(self):
        for var in (self.d_name, self.d_pan, self.d_email, self.d_phone, self.d_city): var.set("")
        self.selected_donor_id = None
        self.d_tree.selection_remove(self.d_tree.selection())

    def on_donor_select(self, _event):
        sel = self.d_tree.selection()
        if not sel: return
        row = self.d_tree.item(sel[0], "values")
        self.selected_donor_id = int(row[0])
        for var, value in zip((self.d_name,self.d_pan,self.d_email,self.d_phone,self.d_city), row[1:]):
            var.set(value)

    def load_donors(self):
        self.fill_tree(
        self.d_tree,
        "SELECT donor_id,name,pan_number,email,phone,city FROM donors ORDER BY donor_id ASC"
    )

    def search_donors(self):
        term = f"%{self.d_search.get().strip()}%"
        self.fill_tree(self.d_tree, """SELECT donor_id,name,pan_number,email,phone,city FROM donors
            WHERE name LIKE ? OR pan_number LIKE ? OR city LIKE ? ORDER BY donor_id DESC""", (term,term,term))

    # ---------------- CAUSES ----------------
    def build_cause_tab(self):
        box = ttk.LabelFrame(self.cause_tab, text="  ♥  Cause Details  ", padding=10)
        box.pack(fill="x")

        self.c_title = tk.StringVar()
        self.c_target = tk.StringVar()
        self.c_raised = tk.StringVar(value="0")

        ttk.Label(box, text="Cause Title *").grid(
        row=0, column=0, sticky="w", padx=6, pady=5
    )

        self.cause_title_combo = ttk.Combobox(
        box,
        textvariable=self.c_title,
        values=[
            "Education Support",
            "Medical Assistance",
            "Food Distribution",
            "Farmer Welfare"
        ],
        state="normal",
        width=22
    )

        self.cause_title_combo.grid(
        row=0, column=1, sticky="ew", padx=6, pady=5
    )

        self.field(box, "Target Amount (₹) *", self.c_target, 0, 2)
        self.field(box, "Raised Amount (₹)", self.c_raised, 1, 0)

        self.action_buttons(box, [
        ("Add Cause", self.add_cause),
        ("Update Selected", self.update_cause),
        ("Delete Selected", self.delete_cause),
        ("Clear", self.clear_cause)
    ], row=2)

        search = ttk.Frame(self.cause_tab)
        search.pack(fill="x", pady=(10, 0))
    
        self.c_search = tk.StringVar()

        ttk.Label(search, text="Search cause:").pack(side="left")
        ttk.Entry(search, textvariable=self.c_search, width=28).pack(side="left", padx=6)
        ttk.Button(search, text="⌕  Search", command=self.search_causes, style="Primary.TButton").pack(side="left")
        ttk.Button(search, text="Show All", command=self.load_causes).pack(side="left", padx=5)

        self.c_tree = self.make_tree(
        self.cause_tab,
        ("id", "title", "target", "raised"),
        ("Cause ID", "Title", "Target Amount (₹)", "Raised Amount (₹)")
    )

        self.c_tree.bind("<<TreeviewSelect>>", self.on_cause_select)


    def cause_values(self):
        title = self.c_title.get().strip()
        if not title: raise ValueError("Enter a cause title.")
        try:
            target = float(self.c_target.get())
            raised = float(self.c_raised.get() or 0)
        except ValueError: raise ValueError("Target and raised amounts must be numbers.")
        if target < 0 or raised < 0: raise ValueError("Amounts cannot be negative.")
        return title, target, raised

    def add_cause(self):
        try:
            v = self.cause_values()
            with get_connection() as conn:
                conn.execute("INSERT INTO causes(title,target_amount,raised_amount) VALUES(?,?,?)", v); conn.commit()
            messagebox.showinfo("Success","Cause added.")
            self.clear_cause(); self.load_causes(); self.refresh_cause_choices()
        except ValueError as e: messagebox.showwarning("Input Validation",str(e))
        except sqlite3.IntegrityError: messagebox.showerror("Database Error","Cause title already exists.")
        except sqlite3.Error as e: messagebox.showerror("Database Error",str(e))

    def update_cause(self):
        if not self.selected_cause_id:
            messagebox.showwarning("Select Record","Select a cause first."); return
        try:
            v = self.cause_values()
            with get_connection() as conn:
                conn.execute("UPDATE causes SET title=?,target_amount=?,raised_amount=? WHERE cause_id=?",
                             (*v,self.selected_cause_id)); conn.commit()
            messagebox.showinfo("Success","Cause updated.")
            self.clear_cause(); self.load_causes(); self.refresh_cause_choices()
        except ValueError as e: messagebox.showwarning("Input Validation",str(e))
        except sqlite3.IntegrityError: messagebox.showerror("Database Error","Cause title already exists.")
        except sqlite3.Error as e: messagebox.showerror("Database Error",str(e))

    def delete_cause(self):
        if not self.selected_cause_id:
            messagebox.showwarning("Select Record","Select a cause first."); return
        if not messagebox.askyesno("Confirm Delete","Delete this cause?"): return
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM causes WHERE cause_id=?",(self.selected_cause_id,)); conn.commit()
            messagebox.showinfo("Success","Cause deleted.")
            self.clear_cause(); self.load_causes(); self.refresh_cause_choices()
        except sqlite3.IntegrityError:
            messagebox.showerror("Cannot Delete","This cause has donations. Delete those donations first.")
        except sqlite3.Error as e: messagebox.showerror("Database Error",str(e))

    def clear_cause(self):
        self.c_title.set(""); self.c_target.set(""); self.c_raised.set("0")
        self.selected_cause_id = None
        self.c_tree.selection_remove(self.c_tree.selection())

    def on_cause_select(self,_event):
        sel=self.c_tree.selection()
        if not sel:return
        row=self.c_tree.item(sel[0],"values"); self.selected_cause_id=int(row[0])
        self.c_title.set(row[1]); self.c_target.set(row[2]); self.c_raised.set(row[3])

    def load_causes(self):
        self.fill_tree(
        self.c_tree,
        "SELECT cause_id,title,target_amount,raised_amount FROM causes ORDER BY cause_id ASC"
    )
    def search_causes(self):
        self.fill_tree(self.c_tree,"SELECT cause_id,title,target_amount,raised_amount FROM causes WHERE title LIKE ? ORDER BY cause_id DESC",
                       (f"%{self.c_search.get().strip()}%",))

    # ---------------- DONATIONS ----------------
    def build_donation_tab(self):
        box=ttk.LabelFrame(self.donation_tab,text="  🎁  Record a Donation  ",padding=10); box.pack(fill="x")
        self.donor_choice=tk.StringVar(); self.cause_choice=tk.StringVar()
        self.amount=tk.StringVar(); self.donation_date=tk.StringVar(value=date.today().isoformat())
        self.issue_80g=tk.IntVar(value=0)
        ttk.Label(box,text="Donor *").grid(row=0,column=0,sticky="w",padx=6,pady=5)
        self.donor_combo=ttk.Combobox(box,textvariable=self.donor_choice,state="readonly",width=28)
        self.donor_combo.grid(row=0,column=1,padx=6,pady=5)
        ttk.Label(box,text="Cause *").grid(row=0,column=2,sticky="w",padx=6,pady=5)
        self.cause_combo=ttk.Combobox(box,textvariable=self.cause_choice,state="readonly",width=28)
        self.cause_combo.grid(row=0,column=3,padx=6,pady=5)
        self.field(box,"Amount (₹) *",self.amount,1,0)
        self.field(box,"Date (YYYY-MM-DD) *",self.donation_date,1,2)
        ttk.Checkbutton(box,text="Issue 80G Certificate",variable=self.issue_80g).grid(row=2,column=0,sticky="w",padx=8,pady=5)
        self.action_buttons(box,[("Add Donation",self.add_donation),("Update Selected",self.update_donation),
                                 ("Delete Selected",self.delete_donation),("Clear",self.clear_donation)],row=3)
        search=ttk.Frame(self.donation_tab); search.pack(fill="x",pady=(10,0))
        self.d_search_var=tk.StringVar()
        ttk.Label(search,text="Search by receipt / donor / cause:").pack(side="left")
        ttk.Entry(search,textvariable=self.d_search_var,width=28).pack(side="left",padx=6)
        ttk.Button(search,text="⌕  Search",command=self.search_donations,style="Primary.TButton").pack(side="left")
        ttk.Button(search,text="Show All",command=self.load_donations).pack(side="left",padx=5)
        self.don_tree=self.make_tree(self.donation_tab,
            ("id","donor","cause","amount","date","receipt","80g"),
            ("Donation ID","Donor","Cause","Amount (₹)","Date","Receipt No.","80G"))
        self.don_tree.bind("<<TreeviewSelect>>",self.on_donation_select)

    def donation_values(self):
        donor_id=self.choice_id(self.donor_choice.get())
        cause_id=self.choice_id(self.cause_choice.get())
        if not donor_id or not cause_id: raise ValueError("Add/select a donor and a cause first.")
        try: amount=float(self.amount.get())
        except ValueError: raise ValueError("Donation amount must be a number.")
        if amount<=0: raise ValueError("Donation amount must be greater than zero.")
        d=self.donation_date.get().strip()
        try: datetime.strptime(d,"%Y-%m-%d")
        except ValueError: raise ValueError("Date must be in YYYY-MM-DD format.")
        return donor_id,cause_id,amount,d,self.issue_80g.get()

    def add_donation(self):
        try:
            donor_id,cause_id,amount,d,flag=self.donation_values()
            receipt="NGO-"+datetime.now().strftime("%Y%m%d%H%M%S%f")[-16:]
            with get_connection() as conn:
                conn.execute("""INSERT INTO donations(donor_id,cause_id,amount,donation_date,receipt_no,is_80g_issued)
                                VALUES(?,?,?,?,?,?)""",(donor_id,cause_id,amount,d,receipt,flag))
                conn.execute("UPDATE causes SET raised_amount=raised_amount+? WHERE cause_id=?",(amount,cause_id))
                conn.commit()
            messagebox.showinfo("Donation Saved",f"Donation recorded successfully.\\nReceipt: {receipt}")
            self.clear_donation(); self.load_donations(); self.load_causes(); self.load_ledger()
        except ValueError as e: messagebox.showwarning("Input Validation",str(e))
        except sqlite3.Error as e: messagebox.showerror("Database Error",str(e))

    def update_donation(self):
        if not self.selected_donation_id:
            messagebox.showwarning("Select Record","Select a donation first."); return
        try:
            donor_id,cause_id,amount,d,flag=self.donation_values()
            with get_connection() as conn:
                old=conn.execute("SELECT cause_id,amount FROM donations WHERE donation_id=?",(self.selected_donation_id,)).fetchone()
                if old:
                    conn.execute("UPDATE causes SET raised_amount=raised_amount-? WHERE cause_id=?",(old["amount"],old["cause_id"]))
                    conn.execute("UPDATE causes SET raised_amount=raised_amount+? WHERE cause_id=?",(amount,cause_id))
                    conn.execute("""UPDATE donations SET donor_id=?,cause_id=?,amount=?,donation_date=?,is_80g_issued=?
                                    WHERE donation_id=?""",(donor_id,cause_id,amount,d,flag,self.selected_donation_id))
                    conn.commit()
            messagebox.showinfo("Success","Donation updated.")
            self.clear_donation(); self.load_donations(); self.load_causes(); self.load_ledger()
        except ValueError as e: messagebox.showwarning("Input Validation",str(e))
        except sqlite3.Error as e: messagebox.showerror("Database Error",str(e))

    def delete_donation(self):
        if not self.selected_donation_id:
            messagebox.showwarning("Select Record","Select a donation first."); return
        if not messagebox.askyesno("Confirm Delete","Delete this donation?"): return
        try:
            with get_connection() as conn:
                old=conn.execute("SELECT cause_id,amount FROM donations WHERE donation_id=?",(self.selected_donation_id,)).fetchone()
                if old:
                    conn.execute("UPDATE causes SET raised_amount=raised_amount-? WHERE cause_id=?",(old["amount"],old["cause_id"]))
                    conn.execute("DELETE FROM donations WHERE donation_id=?",(self.selected_donation_id,))
                    conn.commit()
            messagebox.showinfo("Success","Donation deleted.")
            self.clear_donation(); self.load_donations(); self.load_causes(); self.load_ledger()
        except sqlite3.Error as e: messagebox.showerror("Database Error",str(e))

    def clear_donation(self):
        self.donor_choice.set(""); self.cause_choice.set(""); self.amount.set("")
        self.donation_date.set(date.today().isoformat()); self.issue_80g.set(0)
        self.selected_donation_id=None
        self.don_tree.selection_remove(self.don_tree.selection())

    def on_donation_select(self,_event):
        sel=self.don_tree.selection()
        if not sel:return
        row=self.don_tree.item(sel[0],"values")
        self.selected_donation_id=int(row[0])
        with get_connection() as conn:
            rec=conn.execute("SELECT donor_id,cause_id,amount,donation_date,is_80g_issued FROM donations WHERE donation_id=?",
                             (self.selected_donation_id,)).fetchone()
        if rec:
            self.donor_choice.set(self.choice_label(self.donor_map,rec["donor_id"]))
            self.cause_choice.set(self.choice_label(self.cause_map,rec["cause_id"]))
            self.amount.set(str(rec["amount"])); self.donation_date.set(rec["donation_date"])
            self.issue_80g.set(rec["is_80g_issued"])

    
    def load_donations(self):
        sql = """
            SELECT
                d.donation_id,
                dr.name,
                c.title,
                d.amount,
                d.donation_date,
                d.receipt_no,
                CASE d.is_80g_issued
                    WHEN 1 THEN 'Yes'
                    ELSE 'No'
                END
            FROM donations d
            JOIN donors dr ON d.donor_id = dr.donor_id
            JOIN causes c ON d.cause_id = c.cause_id
            ORDER BY d.donation_id ASC
        """
        self.fill_tree(self.don_tree, sql)

    def search_donations(self):
        term=f"%{self.d_search_var.get().strip()}%"
        sql="""SELECT d.donation_id,dr.name,c.title,d.amount,d.donation_date,d.receipt_no,
                      CASE d.is_80g_issued WHEN 1 THEN 'Yes' ELSE 'No' END
               FROM donations d JOIN donors dr ON d.donor_id=dr.donor_id
               JOIN causes c ON d.cause_id=c.cause_id
               WHERE d.receipt_no LIKE ? OR dr.name LIKE ? OR c.title LIKE ?
               ORDER BY d.donation_id DESC"""
        self.fill_tree(self.don_tree,sql,(term,term,term))

    # ---------------- LEDGER ----------------
    def build_ledger_tab(self):
        bar=ttk.Frame(self.ledger_tab); bar.pack(fill="x")
        ttk.Label(bar,text="Choose donor:").pack(side="left")
        self.ledger_choice=tk.StringVar()
        self.ledger_combo=ttk.Combobox(bar,textvariable=self.ledger_choice,state="readonly",width=35)
        self.ledger_combo.pack(side="left",padx=8)
        ttk.Button(bar,text="Show Contribution Ledger",command=self.load_ledger).pack(side="left")
        self.ledger_tree=self.make_tree(self.ledger_tab,
            ("date","receipt","cause","amount","80g"),
            ("Donation Date","Receipt No.","Cause","Amount (₹)","80G Certificate"))

    def load_ledger(self):
        if not hasattr(self,"ledger_tree"): return
        donor_id=self.choice_id(self.ledger_choice.get())
        if not donor_id:
            self.fill_tree(self.ledger_tree,"SELECT donation_date,receipt_no,cause_id,amount,is_80g_issued FROM donations WHERE 1=0")
            return
        sql="""SELECT d.donation_date,d.receipt_no,c.title,d.amount,
                      CASE d.is_80g_issued WHEN 1 THEN 'Yes' ELSE 'No' END
               FROM donations d JOIN causes c ON d.cause_id=c.cause_id
               WHERE d.donor_id=? ORDER BY d.donation_date DESC"""
        self.fill_tree(self.ledger_tree,sql,(donor_id,))

    # ---------------- HELPERS ----------------
    def fill_tree(self,tree,sql,params=()):
        for item in tree.get_children(): tree.delete(item)
        with get_connection() as conn:
            rows=conn.execute(sql,params).fetchall()
        for row in rows: tree.insert("","end",values=tuple(row))

    def choice_id(self,label):
        try: return int(label.split(" | ",1)[0])
        except (ValueError,AttributeError): return None

    def choice_label(self,mapping,record_id):
        return mapping.get(record_id,"")

    def refresh_donor_choices(self):
        with get_connection() as conn:
            rows=conn.execute("SELECT donor_id,name FROM donors ORDER BY donor_id ASC").fetchall()
        self.donor_map={r["donor_id"]:f'{r["donor_id"]} | {r["name"]}' for r in rows}
        values=list(self.donor_map.values())
        if hasattr(self,"donor_combo"): self.donor_combo["values"]=values
        if hasattr(self,"ledger_combo"):
            self.ledger_combo["values"]=values
            if self.ledger_choice.get() not in values: self.ledger_choice.set("")

    def refresh_cause_choices(self):
        with get_connection() as conn:
           rows=conn.execute("SELECT cause_id,title FROM causes ORDER BY cause_id ASC").fetchall()
        self.cause_map={r["cause_id"]:f'{r["cause_id"]} | {r["title"]}' for r in rows}
        if hasattr(self,"cause_combo"): self.cause_combo["values"]=list(self.cause_map.values())

    def refresh_all(self):
        self.refresh_donor_choices(); self.refresh_cause_choices()
        self.load_donors(); self.load_causes(); self.load_donations(); self.load_ledger()

if __name__ == "__main__":
    root=tk.Tk()
    app=CharityTracker(root)
    root.mainloop()
