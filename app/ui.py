import tkinter as tk
from tkinter import ttk, messagebox
from .client import HttpClient
from .models import RequestData, ResponseData
from . import storage
import json

class PostmanUI:
    def __init__(self, root):
        self.root = root
        self.root.title("APIMan (Tkinter)")
        self.client = HttpClient()

        self.saved = storage.load_collection()

        self._build_layout()

    def _build_layout(self):
        root = self.root

        # Ліва панель (колекції)
        frame_left = ttk.Frame(root)
        frame_left.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        ttk.Label(frame_left, text="Collections").pack(anchor="w")

        self.listbox = tk.Listbox(frame_left, width=25, height=25)
        self.listbox.pack(fill=tk.Y)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

        for name in self.saved:
            self.listbox.insert(tk.END, name)

        btn_frame = ttk.Frame(frame_left)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="New", command=self.new_request).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Save", command=self.save_request).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Delete", command=self.delete_request).pack(side=tk.LEFT)

        # Права панель (запит)
        frame_right = ttk.Frame(root)
        frame_right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        top = ttk.Frame(frame_right)
        top.pack(fill=tk.X)

        self.method_var = tk.StringVar(value="GET")
        ttk.Combobox(top, textvariable=self.method_var, values=["GET","POST","PUT","DELETE","PATCH"], width=7).pack(side=tk.LEFT)

        self.url_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.url_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        ttk.Button(top, text="Send", command=self.send_request).pack(side=tk.LEFT)

        # Tabs
        tabs = ttk.Notebook(frame_right)
        tabs.pack(fill=tk.BOTH, expand=True, pady=5)

        self.params_text = tk.Text(tabs, height=6)
        self.headers_text = tk.Text(tabs, height=6)
        self.body_text = tk.Text(tabs, height=8)
        self.response_text = tk.Text(tabs)

        tabs.add(self.params_text, text="Params")
        tabs.add(self.headers_text, text="Headers")
        tabs.add(self.body_text, text="Body")
        tabs.add(self.response_text, text="Response")

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(root, textvariable=self.status_var).pack(fill=tk.X)

    # ===== utility =====
    def parse_kv_text(self, widget: tk.Text):
        out = {}
        for line in widget.get("1.0", tk.END).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip()
        return out

    # ===== events =====
    def new_request(self):
        self.method_var.set("GET")
        self.url_var.set("")
        self.params_text.delete("1.0", tk.END)
        self.headers_text.delete("1.0", tk.END)
        self.body_text.delete("1.0", tk.END)
        self.status_var.set("New request")

    def save_request(self):
        name = tk.simpledialog.askstring("Save", "Name for request:")
        if not name:
            return
        req = self.build_request()
        self.saved[name] = req
        self.listbox.delete(0, tk.END)
        for n in self.saved:
            self.listbox.insert(tk.END, n)
        storage.save_collection(self.saved)
        self.status_var.set(f"Saved {name}")

    def delete_request(self):
        sel = self.listbox.curselection()
        if not sel:
            return
        name = self.listbox.get(sel[0])
        if name in self.saved:
            del self.saved[name]
        self.listbox.delete(sel[0])
        storage.save_collection(self.saved)
        self.status_var.set(f"Deleted {name}")

    def on_select(self, event):
        sel = self.listbox.curselection()
        if not sel:
            return
        name = self.listbox.get(sel[0])
        req = self.saved.get(name)
        if not req:
            return
        self.method_var.set(req.method)
        self.url_var.set(req.url)

        self.params_text.delete("1.0", tk.END)
        for k, v in req.params.items():
            self.params_text.insert(tk.END, f"{k}: {v}")

        self.headers_text.delete("1.0", tk.END)
        for k, v in req.headers.items():
            self.headers_text.insert(tk.END, f"{k}: {v}")

        self.body_text.delete("1.0", tk.END)
        self.body_text.insert(tk.END, req.body)

        self.status_var.set(f"Loaded {name}")

    def build_request(self) -> RequestData:
        return RequestData(
            method=self.method_var.get(),
            url=self.url_var.get(),
            params=self.parse_kv_text(self.params_text),
            headers=self.parse_kv_text(self.headers_text),
            body=self.body_text.get("1.0", tk.END).strip(),
        )

    def send_request(self):
        req = self.build_request()
        self.status_var.set("Sending...")
        self.response_text.delete("1.0", tk.END)

        def callback(resp: ResponseData):
            self.root.after(0, lambda: self.show_response(resp))

        self.client.send_async(req, callback)

    def show_response(self, resp: ResponseData):
        if resp.error:
            self.response_text.insert(tk.END, f"ERROR: {resp.error}")
            self.status_var.set("Error")
        else:
            hdr = json.dumps(resp.headers, indent=2)
            text = f"HTTP {resp.status_code}\n" + \
                f"Headers:\n{hdr}\n" + \
                f"Body:\n{resp.body}"
            self.response_text.insert(tk.END, text)
            self.status_var.set("Done")
