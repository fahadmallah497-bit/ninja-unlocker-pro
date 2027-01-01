import os
import shutil
import subprocess
import threading
from datetime import datetime
import customtkinter as ctk
from tkinter import filedialog

APP_TITLE = "Ninja Core Suite — Project Kage-27"
WATERMARK = (
    "Watermark 2027  |  Developer: Fahad Mallah  |  Powered by NinjaCore  |  "
    "03406348515  |  fahadmallah001@gmail.com"
)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class NinjaCoreSuite(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1020x680")
        self.minsize(880, 580)

        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.active_proc = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_tabs()
        self._build_console()
        self._build_footer()
        self._refresh_binaries()

    def _find_bin(self, names):
        for name in names:
            local = os.path.join(self.base_dir, "tools", "platform-tools", name)
            if os.path.isfile(local):
                return local
            found = shutil.which(name)
            if found:
                return found
        return None

    def _build_header(self):
        header = ctk.CTkFrame(self, corner_radius=0, fg_color="#0f172a")
        header.grid(row=0, column=0, sticky="ew")

        ctk.CTkLabel(
            header,
            text="NINJA CORE SUITE",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#38bdf8",
        ).pack(side="left", padx=18, pady=12)

        self.status_lbl = ctk.CTkLabel(
            header,
            text="Checking binaries...",
            font=ctk.CTkFont(size=12),
            text_color="#94a3b8",
        )
        self.status_lbl.pack(side="right", padx=18)

    def _build_tabs(self):
        self.tabs = ctk.CTkTabview(self, height=190)
        self.tabs.grid(row=1, column=0, sticky="ew", padx=14, pady=(10, 6))

        tab_adb = self.tabs.add("ADB & Device")
        tab_fb = self.tabs.add("Fastboot")
        tab_mtk = self.tabs.add("MTK Backend")
        tab_about = self.tabs.add("About & Logs")

        # ADB tab
        ctk.CTkButton(tab_adb, text="Devices (-l)", command=lambda: self._run_adb(["devices", "-l"])).grid(row=0, column=0, padx=6, pady=6)
        ctk.CTkButton(tab_adb, text="Model & Android", command=self._adb_info).grid(row=0, column=1, padx=6, pady=6)
        ctk.CTkButton(tab_adb, text="Reboot System", command=lambda: self._run_adb(["reboot"])).grid(row=0, column=2, padx=6, pady=6)
        ctk.CTkButton(tab_adb, text="Reboot Bootloader", command=lambda: self._run_adb(["reboot", "bootloader"])).grid(row=1, column=0, padx=6, pady=6)
        ctk.CTkButton(tab_adb, text="Reboot Recovery", command=lambda: self._run_adb(["reboot", "recovery"])).grid(row=1, column=1, padx=6, pady=6)
        ctk.CTkButton(tab_adb, text="3rd-Party Packages", command=lambda: self._run_adb(["shell", "pm", "list", "packages", "-3"])).grid(row=1, column=2, padx=6, pady=6)

        # Fastboot tab
        ctk.CTkButton(tab_fb, text="Getvar All", command=lambda: self._run_fb(["getvar", "all"])).grid(row=0, column=0, padx=6, pady=6)
        ctk.CTkButton(tab_fb, text="Reboot Bootloader", command=lambda: self._run_fb(["reboot-bootloader"])).grid(row=0, column=1, padx=6, pady=6)
        ctk.CTkButton(tab_fb, text="Continue Boot", command=lambda: self._run_fb(["continue"])).grid(row=0, column=2, padx=6, pady=6)

        # MTK tab
        self.mtk_entry = ctk.CTkEntry(tab_mtk, width=420, placeholder_text="Path to mtkclient/mtk.py (optional)")
        self.mtk_entry.grid(row=0, column=0, columnspan=2, padx=6, pady=6, sticky="ew")
        ctk.CTkButton(tab_mtk, text="Browse mtk.py", command=self._browse_mtk).grid(row=0, column=2, padx=6, pady=6)
        ctk.CTkButton(tab_mtk, text="Run Identify", command=self._run_mtk_identify).grid(row=1, column=0, padx=6, pady=6)

        # About & Logs tab
        ctk.CTkButton(tab_about, text="Refresh Binaries", command=self._refresh_binaries).grid(row=0, column=0, padx=6, pady=6)
        ctk.CTkButton(tab_about, text="Stop Running Task", fg_color="#b91c1c", command=self._stop_proc).grid(row=0, column=1, padx=6, pady=6)
        ctk.CTkButton(tab_about, text="Export Log (.txt)", command=self._export_log).grid(row=0, column=2, padx=6, pady=6)
        ctk.CTkButton(tab_about, text="Clear Console", fg_color="#334155", command=self._clear_log).grid(row=1, column=0, padx=6, pady=6)

    def _build_console(self):
        self.console = ctk.CTkTextbox(self, font=("Consolas", 12))
        self.console.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 8))
        self.grid_rowconfigure(2, weight=1)
        self._log("Ready. Real output and exit codes will appear here.")

    def _build_footer(self):
        footer = ctk.CTkFrame(self, height=34, corner_radius=0, fg_color="#111827")
        footer.grid(row=3, column=0, sticky="ew")
        ctk.CTkLabel(footer, text=WATERMARK, font=ctk.CTkFont(size=11, weight="bold")).pack(pady=6)

    def _log(self, msg):
        self.after(0, self._append, msg)

    def _append(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self.console.insert("end", f"[{ts}] {msg}\n")
        self.console.see("end")

    def _clear_log(self):
        self.console.delete("1.0", "end")

    def _export_log(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.console.get("1.0", "end"))
            self._log(f"Saved log to {path}")

    def _browse_mtk(self):
        path = filedialog.askopenfilename(filetypes=[("Python script", "*.py"), ("All files", "*.*")])
        if path:
            self.mtk_entry.delete(0, "end")
            self.mtk_entry.insert(0, path)

    def _refresh_binaries(self):
        self.adb = self._find_bin(["adb.exe", "adb"])
        self.fb = self._find_bin(["fastboot.exe", "fastboot"])
        self.status_lbl.configure(
            text=f"ADB: {'OK' if self.adb else 'MISSING'}  |  Fastboot: {'OK' if self.fb else 'MISSING'}"
        )

    def _stop_proc(self):
        if self.active_proc and self.active_proc.poll() is None:
            self.active_proc.terminate()
            self._log("Terminated active process.")
        else:
            self._log("No active process running.")

    def _exec(self, cmd):
        def worker():
            self._log(f"$ {' '.join(cmd)}")
            try:
                self.active_proc = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
                )
                out, err = self.active_proc.communicate(timeout=45)
                if out.strip():
                    self._log(out.strip())
                if err.strip():
                    self._log(f"STDERR: {err.strip()}")
                self._log(f"Exit code: {self.active_proc.returncode}")
            except Exception as exc:
                self._log(f"Error: {exc}")
            finally:
                self.active_proc = None

        threading.Thread(target=worker, daemon=True).start()

    def _run_adb(self, args):
        if not self.adb:
            self._log("adb not found. Place platform-tools in tools/platform-tools/ or add to PATH.")
            return
        self._exec([self.adb] + args)

    def _run_fb(self, args):
        if not self.fb:
            self._log("fastboot not found.")
            return
        self._exec([self.fb] + args)

    def _adb_info(self):
        self._run_adb(["shell", "getprop", "ro.product.model"])
        self._run_adb(["shell", "getprop", "ro.build.version.release"])

    def _run_mtk_identify(self):
        script = self.mtk_entry.get().strip() or os.path.join(self.base_dir, "tools", "mtkclient", "mtk.py")
        if not os.path.isfile(script):
            self._log("mtk.py not found. Select local mtkclient/mtk.py first.")
            return
        self._exec(["python", script, "identify"])


if __name__ == "__main__":
    NinjaCoreSuite().mainloop()
