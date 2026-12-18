
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime


# ==========================================
# 1. CUSTOMER CLASS
# ==========================================

class Customer:
    def __init__(self, token, name, service, vip=False):
        self.token = token
        self.name = name
        self.service = service
        self.vip = vip
        self.status = "Waiting"
        self.created = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ==========================================
# 2. LINKED LIST
# Stores all customer records
# ==========================================

class Node:
    def __init__(self, customer):
        self.customer = customer
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def append(self, customer):
        new_node = Node(customer)

        if self.head is None:
            self.head = new_node
            return

        current = self.head
        while current.next:
            current = current.next

        current.next = new_node

    def find(self, token):
        current = self.head

        while current:
            if current.customer.token == token:
                return current.customer
            current = current.next

        return None

    def get_all(self):
        result = []
        current = self.head

        while current:
            result.append(current.customer)
            current = current.next

        return result


# ==========================================
# 3. QUEUE (FIFO)
# Normal customers
# ==========================================

class QueueNode:
    def __init__(self, customer):
        self.customer = customer
        self.next = None


class Queue:
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, customer):
        node = QueueNode(customer)

        if self.rear is None:
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node

        self.size += 1

    def dequeue(self):
        if self.front is None:
            return None

        customer = self.front.customer
        self.front = self.front.next

        if self.front is None:
            self.rear = None

        self.size -= 1
        return customer

    def add_front(self, customer):
        node = QueueNode(customer)
        node.next = self.front
        self.front = node

        if self.rear is None:
            self.rear = node

        self.size += 1

    def get_all(self):
        result = []
        current = self.front

        while current:
            result.append(current.customer)
            current = current.next

        return result

    def is_empty(self):
        return self.front is None


# ==========================================
# 4. PRIORITY QUEUE
# VIP customers
# ==========================================

class PriorityQueue:
    def __init__(self):
        self.items = []
        self.sequence = 0

    def enqueue(self, customer):
        self.sequence += 1

        # Lower number means higher priority
        priority = 1 if customer.vip else 2

        self.items.append(
            (priority, self.sequence, customer)
        )

        self.items.sort(key=lambda x: (x[0], x[1]))

    def dequeue(self):
        if not self.items:
            return None

        return self.items.pop(0)[2]

    def add_front(self, customer):
        self.sequence += 1
        self.items.insert(
            0, (1 if customer.vip else 2,
                -self.sequence, customer)
        )

    def get_all(self):
        return [item[2] for item in self.items]

    def is_empty(self):
        return len(self.items) == 0


# ==========================================
# 5. STACK (LIFO)
# Recently served customers
# ==========================================

class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if not self.items:
            return None

        return self.items.pop()

    def get_all(self):
        return list(reversed(self.items))

    def is_empty(self):
        return len(self.items) == 0


# ==========================================
# 6. BANK MANAGEMENT SYSTEM
# ==========================================

class BankSystem:

    def __init__(self):
        self.customers = LinkedList()
        self.normal_queue = Queue()
        self.vip_queue = PriorityQueue()
        self.served_stack = Stack()

        self.next_token = 101
        self.current_customer = None

        self.load_data()

    def generate_token(self, name, service, vip=False):

        customer = Customer(
            self.next_token,
            name,
            service,
            vip
        )

        self.next_token += 1

        self.customers.append(customer)

        if vip:
            self.vip_queue.enqueue(customer)
        else:
            self.normal_queue.enqueue(customer)

        self.save_data()
        return customer

    def call_next(self):

        if not self.vip_queue.is_empty():
            customer = self.vip_queue.dequeue()

        elif not self.normal_queue.is_empty():
            customer = self.normal_queue.dequeue()

        else:
            return None

        customer.status = "Served"
        self.current_customer = customer

        self.served_stack.push({
            "customer": customer,
            "was_vip": customer.vip
        })

        self.save_data()
        return customer

    def undo_service(self):

        record = self.served_stack.pop()

        if record is None:
            return None

        customer = record["customer"]
        was_vip = record["was_vip"]

        customer.status = "Waiting"

        if was_vip:
            self.vip_queue.add_front(customer)
        else:
            self.normal_queue.add_front(customer)

        self.current_customer = None

        self.save_data()
        return customer

    def search_customer(self, token):
        return self.customers.find(token)

    def get_statistics(self):
        all_customers = self.customers.get_all()

        total = len(all_customers)
        waiting = (
            self.normal_queue.size +
            len(self.vip_queue.items)
        )
        served = len(self.served_stack.items)
        vip = sum(1 for c in all_customers if c.vip)

        return total, waiting, served, vip

    # ======================================
    # SAVE DATA IN JSON FILE
    # ======================================

    def save_data(self):

        data = {
            "next_token": self.next_token,

            "customers": [
                {
                    "token": c.token,
                    "name": c.name,
                    "service": c.service,
                    "vip": c.vip,
                    "status": c.status,
                    "created": c.created
                }
                for c in self.customers.get_all()
            ],

            "normal_queue": [
                c.token for c in self.normal_queue.get_all()
            ],

            "vip_queue": [
                c.token for c in self.vip_queue.get_all()
            ],

            "served": [
                {
                    "token": item["customer"].token,
                    "was_vip": item["was_vip"]
                }
                for item in self.served_stack.items
            ]
        }

        with open("bank_data.json", "w") as file:
            json.dump(data, file, indent=4)

    # ======================================
    # LOAD DATA FROM JSON FILE
    # ======================================

    def load_data(self):

        if not os.path.exists("bank_data.json"):
            return

        try:
            with open("bank_data.json", "r") as file:
                data = json.load(file)

            self.next_token = data.get("next_token", 101)

            for item in data.get("customers", []):
                c = Customer(
                    item["token"],
                    item["name"],
                    item["service"],
                    item["vip"]
                )

                c.status = item["status"]
                c.created = item["created"]

                self.customers.append(c)

            for token in data.get("normal_queue", []):
                c = self.search_customer(token)
                if c:
                    self.normal_queue.enqueue(c)

            for token in data.get("vip_queue", []):
                c = self.search_customer(token)
                if c:
                    self.vip_queue.enqueue(c)

            for item in data.get("served", []):
                c = self.search_customer(item["token"])
                if c:
                    self.served_stack.push({
                        "customer": c,
                        "was_vip": item["was_vip"]
                    })

        except (OSError, ValueError, KeyError, TypeError) as error:
            messagebox.showwarning(
                "Data Warning",
                f"Could not load saved data:\n{error}"
            )


# ==========================================
# 7. GUI APPLICATION
# ==========================================

class BankGUI:

    def __init__(self, root):

        self.system = BankSystem()
        self.root = root

        self.root.title("Bank Queue Management System")
        self.root.geometry("1100x700")
        self.root.minsize(850, 600)
        self.root.configure(bg="#eef2f7")

        self.create_widgets()
        self.refresh_all()

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    def create_widgets(self):

        # HEADER
        header = tk.Frame(
            self.root,
            bg="#142d4e",
            height=85
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="BANK QUEUE MANAGEMENT SYSTEM",
            font=("Arial", 22, "bold"),
            fg="white",
            bg="#142d4e"
        ).pack(pady=23)

        # STATISTICS
        stats = tk.Frame(self.root, bg="#eef2f7")
        stats.pack(fill="x", padx=20, pady=12)

        self.stat_labels = []

        titles = [
            "Total Customers",
            "Waiting",
            "Served",
            "VIP Customers"
        ]

        for title in titles:
            card = tk.Frame(
                stats,
                bg="white",
                padx=15,
                pady=12,
                highlightbackground="#d5dce5",
                highlightthickness=1
            )
            card.pack(side="left", expand=True, fill="x", padx=5)

            tk.Label(
                card,
                text=title,
                font=("Arial", 10, "bold"),
                bg="white",
                fg="#526579"
            ).pack()

            value = tk.Label(
                card,
                text="0",
                font=("Arial", 22, "bold"),
                bg="white",
                fg="#142d4e"
            )
            value.pack()

            self.stat_labels.append(value)

        # MAIN AREA
        main = tk.Frame(self.root, bg="#eef2f7")
        main.pack(fill="both", expand=True, padx=20, pady=5)

        # LEFT PANEL
        left = tk.Frame(
            main,
            bg="white",
            padx=15,
            pady=15
        )
        left.pack(side="left", fill="y", padx=(0, 10))

        tk.Label(
            left,
            text="Customer Registration",
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#142d4e"
        ).pack(anchor="w", pady=10)

        tk.Label(
            left,
            text="Customer Name",
            bg="white"
        ).pack(anchor="w")

        self.name_entry = tk.Entry(
            left,
            font=("Arial", 12),
            width=25
        )
        self.name_entry.pack(pady=6)

        tk.Label(
            left,
            text="Bank Service",
            bg="white"
        ).pack(anchor="w")

        self.service_box = ttk.Combobox(
            left,
            values=[
                "Cash Deposit",
                "Cash Withdrawal",
                "Account Opening",
                "Bill Payment",
                "Money Transfer"
            ],
            state="readonly",
            width=23
        )
        self.service_box.pack(pady=6)
        self.service_box.current(0)

        self.vip_var = tk.BooleanVar()

        tk.Checkbutton(
            left,
            text="VIP Customer",
            variable=self.vip_var,
            bg="white",
            font=("Arial", 10)
        ).pack(anchor="w", pady=8)

        self.make_button(
            left,
            "Generate Token",
            self.add_customer,
            "#167d55"
        )

        self.make_button(
            left,
            "Call Next Customer",
            self.call_customer,
            "#1764a5"
        )

        self.make_button(
            left,
            "Undo Last Service",
            self.undo_customer,
            "#b7791f"
        )

        self.make_button(
            left,
            "View Served History",
            self.show_history,
            "#6554a4"
        )

        self.make_button(
            left,
            "Search Customer",
            self.search_customer,
            "#475569"
        )

        # RIGHT PANEL
        right = tk.Frame(
            main,
            bg="white",
            padx=15,
            pady=15
        )
        right.pack(side="right", fill="both", expand=True)

        tk.Label(
            right,
            text="Currently Serving",
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#142d4e"
        ).pack(anchor="w")

        self.current_label = tk.Label(
            right,
            text="No Customer",
            font=("Arial", 18, "bold"),
            bg="#e8f2ff",
            fg="#1764a5",
            pady=15
        )
        self.current_label.pack(fill="x", pady=10)

        tk.Label(
            right,
            text="Waiting Queue",
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#142d4e"
        ).pack(anchor="w", pady=5)

        columns = (
            "Token",
            "Name",
            "Service",
            "Type"
        )

        self.tree = ttk.Treeview(
            right,
            columns=columns,
            show="headings",
            height=17
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=110)

        self.tree.pack(fill="both", expand=True)

        self.tree.tag_configure(
            "VIP",
            background="#fff0c2"
        )

        self.tree.tag_configure(
            "Normal",
            background="#ffffff"
        )

        tk.Label(
            right,
            text="VIP customers are served before normal customers.",
            bg="white",
            fg="#8a5b16",
            font=("Arial", 9, "italic")
        ).pack(anchor="w", pady=8)

    def make_button(self, parent, text, command, color):

        tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            width=23,
            pady=9
        ).pack(pady=6)

    # ======================================
    # GUI BUTTON FUNCTIONS
    # ======================================

    def add_customer(self):

        name = self.name_entry.get().strip()
        service = self.service_box.get()
        vip = self.vip_var.get()

        if not name:
            messagebox.showerror(
                "Error",
                "Please enter customer name."
            )
            return

        customer = self.system.generate_token(
            name,
            service,
            vip
        )

        category = "VIP" if vip else "Normal"

        messagebox.showinfo(
            "Token Generated",
            f"Customer: {name}\n"
            f"Token Number: {customer.token}\n"
            f"Category: {category}"
        )

        self.name_entry.delete(0, tk.END)
        self.vip_var.set(False)

        self.refresh_all()

    def call_customer(self):

        customer = self.system.call_next()

        if customer is None:
            messagebox.showinfo(
                "Queue Empty",
                "No customers are waiting."
            )
            return

        self.current_label.config(
            text=(
                f"Token: {customer.token} | "
                f"{customer.name} | {customer.service}"
            )
        )

        messagebox.showinfo(
            "Now Serving",
            f"Now serving: {customer.name}\n"
            f"Token: {customer.token}"
        )

        self.refresh_all()

    def undo_customer(self):

        customer = self.system.undo_service()

        if customer is None:
            messagebox.showwarning(
                "Undo",
                "No service available to undo."
            )
            return

        self.current_label.config(text="No Customer")

        messagebox.showinfo(
            "Undo Successful",
            f"Token {customer.token} returned to waiting queue."
        )

        self.refresh_all()

    def search_customer(self):

        token = simpledialog.askinteger(
            "Search Customer",
            "Enter Token Number:"
        )

        if token is None:
            return

        customer = self.system.search_customer(token)

        if customer:
            messagebox.showinfo(
                "Customer Found",
                f"Token: {customer.token}\n"
                f"Name: {customer.name}\n"
                f"Service: {customer.service}\n"
                f"Type: {'VIP' if customer.vip else 'Normal'}\n"
                f"Status: {customer.status}\n"
                f"Created: {customer.created}"
            )
        else:
            messagebox.showerror(
                "Not Found",
                "Customer token not found."
            )

    def show_history(self):

        window = tk.Toplevel(self.root)
        window.title("Served Customer History")
        window.geometry("650x400")

        tree = ttk.Treeview(
            window,
            columns=("Token", "Name", "Service", "Type"),
            show="headings"
        )

        for col in ("Token", "Name", "Service", "Type"):
            tree.heading(col, text=col)
            tree.column(col, width=140)

        tree.pack(fill="both", expand=True, padx=10, pady=10)

        for item in self.system.served_stack.get_all():
            c = item["customer"]

            tree.insert(
                "",
                "end",
                values=(
                    c.token,
                    c.name,
                    c.service,
                    "VIP" if c.vip else "Normal"
                )
            )

    # ======================================
    # REFRESH SCREEN
    # ======================================

    def refresh_all(self):

        total, waiting, served, vip = (
            self.system.get_statistics()
        )

        values = [total, waiting, served, vip]

        for label, value in zip(
            self.stat_labels,
            values
        ):
            label.config(text=str(value))

        for item in self.tree.get_children():
            self.tree.delete(item)

        vip_customers = self.system.vip_queue.get_all()
        normal_customers = self.system.normal_queue.get_all()

        for c in vip_customers + normal_customers:

            category = "VIP" if c.vip else "Normal"

            self.tree.insert(
                "",
                "end",
                values=(
                    c.token,
                    c.name,
                    c.service,
                    category
                ),
                tags=(category,)
            )

    def close_app(self):

        self.system.save_data()
        self.root.destroy()


# ==========================================
# 8. START APPLICATION
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    app = BankGUI(root)

    root.mainloop()
