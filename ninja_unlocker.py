import os
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox

APP_TITLE = "Ninja Unlocker Pro [Project Kage-27]"
WATERMARK_TEXT = (
    "Watermark 2027  |  Developer: Fahad Mallah  |  Powered by NinjaCore  |  "
    "Tel: 03406348515  |  Email: fahadmallah001@gmail.com"
)


class NinjaUnlockerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("940x620")
        self.root.minsize(820, 540)
        self.root.configure(bg="#0f172a")

        self.chipset_var = tk.StringVar(value="AUTO / ALL CHIPSETS")
        self.mode_var = tk.StringVar(value="ADB / FASTBOOT")

        self._setup_styles()
        self._build_header()
        self._build_controls()
        self._build_action_grid()
        self._build_console()
        self._build_footer()

    def _setup_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("Card.TFrame", background="#1e293b")
        style.configure("Title.TLabel", background="#0f172a", foreground="#38bdf8", font=("Segoe UI", 18, "bold"))
        style.configure("Sub.TLabel", background="#0f172a", foreground="#94a3b8", font=("Segoe UI", 10))
        style.configure("Lbl.TLabel", background="#1e293b", foreground="#e2e8f0", font=("Segoe UI", 10, "bold"))
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=10)

    def _build_header(self):
        top = tk.Frame(self.root, bg="#0f172a", padx=16, pady=12)
        top.pack(fill="x")
        ttk.Label(top, text="NINJA UNLOCKER", style="Title.TLabel").pack(anchor="w")
        ttk.Label(top, text="Code Name: Project Kage-27  |  Multi-Chipset Service Suite", style="Sub.TLabel").pack(anchor="w")

    def _build_controls(self):
        bar = ttk.Frame(self.root, style="Card.TFrame", padding=12)
        bar.pack(fill="x", padx=16, pady=(0, 10))

        ttk.Label(bar, text="Chipset:", style="Lbl.TLabel").grid(row=0, column=0, padx=(0, 6), sticky="w")
        chip_combo = ttk.Combobox(
            bar,
            textvariable=self.chipset_var,
            state="readonly",
            width=26,
            values=[
                "AUTO / ALL CHIPSETS",
                "MTK (MediaTek Helio / Dimensity)",
                "SPD / UNISOC",
                "Qualcomm Snapdragon",
                "Exynos / Samsung",
            ],
        )
        chip_combo.grid(row=0, column=1, padx=(0, 18))

        ttk.Label(bar, text="Protocol:", style="Lbl.TLabel").grid(row=0, column=2, padx=(0, 6), sticky="w")
        mode_combo = ttk.Combobox(
            bar,
            textvariable=self.mode_var,
            state="readonly",
            width=20,
            values=["ADB / FASTBOOT", "META MODE PRO", "BROM / PRELOADER"],
        )
        mode_combo.grid(row=0, column=3, padx=(0, 18))

        ttk.Button(bar, text="Check ADB Device", style="Action.TButton", command=self.check_adb).grid(row=0, column=4, padx=4)
        ttk.Button(bar, text="Clear Log", style="Action.TButton", command=self.clear_log).grid(row=0, column=5, padx=4)

    def _build_action_grid(self):
        grid = ttk.Frame(self.root, style="Card.TFrame", padding=12)
        grid.pack(fill="x", padx=16, pady=(0, 10))

        actions = [
            ("FRP Erase (ADB)", self.frp_erase_adb),
            ("Plugin Remove (ADB)", self.plugin_remove_adb),
            ("Meta Mode Pro", self.meta_mode_pro),
            ("Plugin Bypass", self.plugin_bypass),
            ("ADB Enable", self.adb_enable),
            ("Factory Reset Disable", self.factory_reset_disable),
            ("Unlock Bootloader", self.unlock_bootloader),
            ("MTK / SPD Flash Prep", self.chipset_prep),
        ]

        for idx, (label, handler) in enumerate(actions):
            r, c = divmod(idx, 4)
            btn = ttk.Button(grid, text=label, style="Action.TButton", command=handler)
            btn.grid(row=r, column=c, padx=6, pady=6, sticky="ew")
            grid.columnconfigure(c, weight=1)

    def _build_console(self):
        box = tk.Frame(self.root, bg="#020617", padx=10, pady=10)
        box.pack(fill="both", expand=True, padx=16, pady=(0, 10))

        self.log_text = tk.Text(
            box,
            bg="#020617",
            fg="#22c55e",
            insertbackground="#22c55e",
            font=("Consolas", 10),
            relief="flat",
            wrap="word",
        )
        self.log_text.pack(fill="both", expand=True)
        self.log("Ready. Connect USB cable and verify drivers before running operations.")

    def _build_footer(self):
        footer = tk.Frame(self.root, bg="#111827", padx=12, pady=8)
        footer.pack(fill="x", side="bottom")
        tk.Label(
            footer,
            text=WATERMARK_TEXT,
            bg="#111827",
            fg="#f8fafc",
            font=("Segoe UI", 9, "bold"),
        ).pack()

    def log(self, msg: str):
        self.root.after(0, self._append_log, msg)

    def _append_log(self, msg: str):
        self.log_text.insert("end", f"[KAGE-27] {msg}\n")
        self.log_text.see("end")

    def clear_log(self):
        self.log_text.delete("1.0", "end")

    def _resolve_binary(self, name: str):
        local_candidate = os.path.join(os.path.dirname(os.path.abspath(__file__)), "platform-tools", name)
        if os.path.exists(local_candidate):
            return local_candidate
        return shutil.which(name)

    def _run_cmd_async(self, args, success_note, fallback_note):
        def worker():
            exe = self._resolve_binary(args[0])
            chip = self.chipset_var.get()
            proto = self.mode_var.get()
            self.log(f"Chipset: {chip} | Protocol: {proto}")

            if not exe:
                self.log(f"Binary '{args[0]}' not found in PATH or platform-tools/. {fallback_note}")
                return

            cmd = [exe] + args[1:]
            self.log(f"Executing: {' '.join(cmd)}")
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if proc.stdout.strip():
                    self.log(proc.stdout.strip())
                if proc.stderr.strip():
                    self.log(f"STDERR: {proc.stderr.strip()}")
                if proc.returncode == 0:
                    self.log(success_note)
                else:
                    self.log(f"Exited with code {proc.returncode}.")
            except Exception as exc:
                self.log(f"Error: {exc}")

        threading.Thread(target=worker, daemon=True).start()

    def check_adb(self):
        self._run_cmd_async(
            ["adb.exe" if os.name == "nt" else "adb", "devices", "-l"],
            "ADB scan complete.",
            "Install Android platform-tools to detect live devices.",
        )

    def frp_erase_adb(self):
        self._run_cmd_async(
            ["adb", "shell", "content", "insert", "--uri", "content://settings/secure", "--bind", "name:s:user_setup_complete", "--bind", "value:i:1"],
            "ADB FRP setup flag routine finished (device-dependent).",
            "Requires authorized ADB connection.",
        )

    def plugin_remove_adb(self):
        self._run_cmd_async(
            ["adb", "shell", "pm", "list", "packages", "-3"],
            "Third-party packages listed for plugin audit.",
            "Connect ADB device first.",
        )

    def meta_mode_pro(self):
        self.log("Meta Mode Pro selected: attach MTK/SPD USB VCOM driver backend for baseband/NV operations.")

    def plugin_bypass(self):
        self.log("Plugin Bypass queue initialized for selected chipset profile.")

    def adb_enable(self):
        self._run_cmd_async(
            ["adb", "tcpip", "5555"],
            "ADB TCP/IP port 5555 command sent.",
            "Enable USB Debugging manually if RSA prompt is blocked.",
        )

    def factory_reset_disable(self):
        self.log("Factory Reset Disable policy check logged (requires MDM/enterprise privileges on modern Android).")

    def unlock_bootloader(self):
        self._run_cmd_async(
            ["fastboot", "oem", "unlock"],
            "Fastboot unlock command dispatched.",
            "Boot device into Fastboot mode and ensure OEM Unlock is enabled.",
        )

    def chipset_prep(self):
        self.log(f"Preparing {self.chipset_var.get()} handshake profile. Verify BROM/VCOM drivers in Device Manager.")


if __name__ == "__main__":
    root = tk.Tk()
    NinjaUnlockerApp(root)
    root.mainloop()
