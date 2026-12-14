#!/usr/bin/env python3
"""PDF Fusion - a desktop PDF utility built with Tkinter and pypdf."""

from __future__ import annotations

import os
import sys
import tempfile
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

from pypdf import PdfReader, PdfWriter, Transformation

try:
    import fitz  # PyMuPDF, optional page preview
except Exception:
    fitz = None

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DND_AVAILABLE = True
    RootBase = TkinterDnD.Tk
except Exception:
    DND_AVAILABLE = False
    RootBase = tk.Tk


APP_NAME = "PDF Fusion"
VERSION = "1.0.0"


class PDFFusionApp(RootBase):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} · {VERSION}")
        self.geometry("1100x720")
        self.minsize(860, 580)
        self.files: list[Path] = []
        self.theme = "dark"
        self.preview_photo = None
        self._build_styles()
        self._build_ui()
        self.apply_theme()
        self._refresh_list()

    def _build_styles(self):
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

    def _palette(self):
        if self.theme == "dark":
            return {
                "bg": "#111827", "panel": "#1f2937", "panel2": "#273449",
                "fg": "#f3f4f6", "muted": "#a7b2c4", "accent": "#60a5fa",
                "accent_fg": "#08111f", "entry": "#111827", "border": "#374151",
                "selected": "#1d4ed8", "danger": "#f87171"
            }
        return {
            "bg": "#f3f6fb", "panel": "#ffffff", "panel2": "#e8eef7",
            "fg": "#172033", "muted": "#637089", "accent": "#2563eb",
            "accent_fg": "#ffffff", "entry": "#ffffff", "border": "#d5deeb",
            "selected": "#bfdbfe", "danger": "#dc2626"
        }

    def apply_theme(self):
        p = self._palette()
        self.configure(bg=p["bg"])
        self.style.configure(".", font=("DejaVu Sans", 10), background=p["bg"], foreground=p["fg"])
        self.style.configure("TFrame", background=p["bg"])
        self.style.configure("Panel.TFrame", background=p["panel"])
        self.style.configure("TLabel", background=p["bg"], foreground=p["fg"])
        self.style.configure("Muted.TLabel", background=p["bg"], foreground=p["muted"])
        self.style.configure("Panel.TLabel", background=p["panel"], foreground=p["fg"])
        self.style.configure("Title.TLabel", background=p["bg"], foreground=p["fg"], font=("DejaVu Sans", 21, "bold"))
        self.style.configure("Subtitle.TLabel", background=p["bg"], foreground=p["muted"], font=("DejaVu Sans", 10))
        self.style.configure("TButton", padding=(12, 8), background=p["panel2"], foreground=p["fg"], bordercolor=p["border"])
        self.style.map("TButton", background=[("active", p["accent"])], foreground=[("active", p["accent_fg"])])
        self.style.configure("Accent.TButton", padding=(15, 9), background=p["accent"], foreground=p["accent_fg"], font=("DejaVu Sans", 10, "bold"))
        self.style.map("Accent.TButton", background=[("active", p["accent"])])
        self.style.configure("Treeview", background=p["panel"], fieldbackground=p["panel"], foreground=p["fg"], rowheight=34, bordercolor=p["border"])
        self.style.configure("Treeview.Heading", background=p["panel2"], foreground=p["fg"], font=("DejaVu Sans", 9, "bold"))
        self.style.map("Treeview", background=[("selected", p["selected"])], foreground=[("selected", p["fg"] if self.theme == "dark" else "#172033")])
        self.style.configure("TSeparator", background=p["border"])
        self.style.configure("Horizontal.TProgressbar", troughcolor=p["panel2"], background=p["accent"])
        self._set_text_colors()

    def _set_text_colors(self):
        p = self._palette()
        if hasattr(self, "preview_canvas"):
            self.preview_canvas.configure(bg=p["panel2"], highlightbackground=p["border"])
        if hasattr(self, "status_label"):
            self.status_label.configure(background=p["bg"], foreground=p["muted"])

    def _build_ui(self):
        outer = ttk.Frame(self, padding=22)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 18))
        titlebox = ttk.Frame(header)
        titlebox.pack(side="left", fill="x", expand=True)
        ttk.Label(titlebox, text="PDF Fusion", style="Title.TLabel").pack(anchor="w")
        ttk.Label(titlebox, text="Merge · split · rotate · remove pages · preview", style="Subtitle.TLabel").pack(anchor="w", pady=(3, 0))
        self.theme_btn = ttk.Button(header, text="☀  Light mode", command=self.toggle_theme)
        self.theme_btn.pack(side="right", padx=(8, 0))

        toolbar = ttk.Frame(outer)
        toolbar.pack(fill="x", pady=(0, 14))
        ttk.Button(toolbar, text="＋  Add PDFs", command=self.add_files).pack(side="left")
        ttk.Button(toolbar, text="Remove selected", command=self.remove_selected).pack(side="left", padx=7)
        ttk.Button(toolbar, text="↑ Move up", command=lambda: self.move_selected(-1)).pack(side="left", padx=(12, 4))
        ttk.Button(toolbar, text="↓ Move down", command=lambda: self.move_selected(1)).pack(side="left")
        ttk.Button(toolbar, text="↻ Refresh", command=self._refresh_list).pack(side="right")

        content = ttk.Frame(outer)
        content.pack(fill="both", expand=True)

        left = ttk.Frame(content)
        left.pack(side="left", fill="both", expand=True, padx=(0, 14))
        ttk.Label(left, text="MERGE QUEUE", font=("DejaVu Sans", 9, "bold")).pack(anchor="w", pady=(0, 8))

        table_frame = ttk.Frame(left)
        table_frame.pack(fill="both", expand=True)
        columns = ("name", "pages", "size", "location")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended")
        self.tree.heading("name", text="PDF file")
        self.tree.heading("pages", text="Pages")
        self.tree.heading("size", text="Size")
        self.tree.heading("location", text="Location")
        self.tree.column("name", width=230, minwidth=140)
        self.tree.column("pages", width=65, anchor="center")
        self.tree.column("size", width=85, anchor="e")
        self.tree.column("location", width=250, minwidth=120)
        yscroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=yscroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        yscroll.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda _e: self.preview_selected())

        if DND_AVAILABLE:
            self.tree.drop_target_register(DND_FILES)
            self.tree.dnd_bind("<<Drop>>", self._on_drop)

        right = ttk.Frame(content, width=300)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        ttk.Label(right, text="QUICK ACTIONS", font=("DejaVu Sans", 9, "bold")).pack(anchor="w", pady=(0, 8))
        self.preview_canvas = tk.Canvas(right, height=250, highlightthickness=1)
        self.preview_canvas.pack(fill="x")
        self.preview_canvas.create_text(150, 125, text="Select a PDF\nfor a page preview", justify="center", fill="#94a3b8", font=("DejaVu Sans", 11))
        ttk.Button(right, text="Preview selected PDF", command=self.preview_selected).pack(fill="x", pady=(10, 6))
        ttk.Button(right, text="Manage pages…", command=self.manage_pages).pack(fill="x", pady=3)
        ttk.Button(right, text="Rotate selected PDF 90°", command=self.rotate_all_pages).pack(fill="x", pady=3)
        ttk.Button(right, text="Split selected PDF", command=self.split_selected).pack(fill="x", pady=3)

        ttk.Separator(right).pack(fill="x", pady=15)
        ttk.Label(right, text="MERGE SETTINGS", font=("DejaVu Sans", 9, "bold")).pack(anchor="w", pady=(0, 8))
        self.bookmark_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(right, text="Keep document outlines/bookmarks", variable=self.bookmark_var).pack(anchor="w")
        ttk.Label(right, text="Files are merged in the order shown on the left.", style="Muted.TLabel", wraplength=270).pack(anchor="w", pady=(7, 0))

        footer = ttk.Frame(outer)
        footer.pack(fill="x", pady=(16, 0))
        self.status_label = tk.Label(footer, text="Ready · Add PDF files to begin", anchor="w")
        self.status_label.pack(side="left", fill="x", expand=True)
        self.merge_btn = ttk.Button(footer, text="Merge PDFs  →", style="Accent.TButton", command=self.merge_pdfs)
        self.merge_btn.pack(side="right")

        if not DND_AVAILABLE:
            self._set_status("Ready · Drag-and-drop optional: install tkinterdnd2 to enable it")

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        self.theme_btn.configure(text="☾  Dark mode" if self.theme == "light" else "☀  Light mode")
        self.apply_theme()
        self._refresh_preview_placeholder()

    def _refresh_preview_placeholder(self):
        self.preview_canvas.delete("all")
        p = self._palette()
        self.preview_canvas.configure(bg=p["panel2"])
        self.preview_canvas.create_text(150, 125, text="Select a PDF\nfor a page preview", justify="center", fill=p["muted"], font=("DejaVu Sans", 11))

    def _set_status(self, text):
        self.status_label.configure(text=text)

    def add_files(self):
        paths = filedialog.askopenfilenames(title="Add PDF files", filetypes=[("PDF documents", "*.pdf"), ("All files", "*.*")])
        self._add_paths(paths)

    def _on_drop(self, event):
        try:
            paths = self.tk.splitlist(event.data)
            self._add_paths(paths)
        except Exception as exc:
            messagebox.showerror("Drop failed", str(exc))

    def _add_paths(self, paths):
        added = 0
        for raw in paths:
            path = Path(raw).expanduser()
            if path.is_file() and path.suffix.lower() == ".pdf" and path not in self.files:
                try:
                    reader = PdfReader(str(path))
                    if reader.is_encrypted:
                        try:
                            reader.decrypt("")
                        except Exception:
                            continue
                    _ = len(reader.pages)
                    self.files.append(path)
                    added += 1
                except Exception:
                    continue
        self._refresh_list()
        self._set_status(f"Added {added} PDF file(s) · {len(self.files)} in queue")
        if added == 0 and paths:
            messagebox.showwarning("No PDFs added", "The selected files could not be opened as PDFs.")

    def _refresh_list(self):
        if not hasattr(self, "tree"):
            return
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, path in enumerate(self.files):
            try:
                pages = len(PdfReader(str(path)).pages)
                size = self._format_size(path.stat().st_size)
            except Exception:
                pages, size = "?", "?"
            self.tree.insert("", "end", iid=str(i), values=(path.name, pages, size, str(path.parent)))
        if hasattr(self, "status_label"):
            self._set_status(f"{len(self.files)} PDF(s) in queue")
        if hasattr(self, "preview_canvas") and not self.tree.selection():
            self._refresh_preview_placeholder()

    @staticmethod
    def _format_size(size):
        if size < 1024 * 1024:
            return f"{size / 1024:.0f} KB"
        return f"{size / (1024 * 1024):.1f} MB"

    def _selected_indices(self):
        return sorted(int(i) for i in self.tree.selection())

    def _on_select(self, _event=None):
        indices = self._selected_indices()
        if indices:
            self._set_status(f"Selected: {len(indices)} file(s)")
            self._render_preview(self.files[indices[0]])
        else:
            self._refresh_preview_placeholder()

    def remove_selected(self):
        indices = self._selected_indices()
        if not indices:
            messagebox.showinfo("Remove files", "Select one or more PDFs first.")
            return
        for i in reversed(indices):
            del self.files[i]
        self._refresh_list()
        self._set_status("Selected files removed from the queue")

    def move_selected(self, direction):
        indices = self._selected_indices()
        if len(indices) != 1:
            messagebox.showinfo("Reorder files", "Select exactly one PDF to move.")
            return
        old = indices[0]
        new = old + direction
        if not 0 <= new < len(self.files):
            return
        self.files[old], self.files[new] = self.files[new], self.files[old]
        self._refresh_list()
        self.tree.selection_set(str(new))
        self.tree.focus(str(new))

    def _selected_path(self):
        indices = self._selected_indices()
        if not indices:
            messagebox.showinfo("Select a PDF", "Select one PDF from the merge queue first.")
            return None
        if len(indices) > 1:
            messagebox.showinfo("Select one PDF", "Choose only one PDF for this action.")
            return None
        return self.files[indices[0]]

    def _render_preview(self, path):
        self.preview_canvas.delete("all")
        p = self._palette()
        self.preview_canvas.configure(bg=p["panel2"])
        if fitz is None:
            self.preview_canvas.create_text(150, 125, text="Install PyMuPDF\nfor page previews", justify="center", fill=p["muted"])
            return
        try:
            doc = fitz.open(path)
            if not doc.page_count:
                raise ValueError("This PDF has no pages.")
            page = doc.load_page(0)
            pix = page.get_pixmap(matrix=fitz.Matrix(0.7, 0.7), alpha=False)
            from PIL import Image, ImageTk
            import io
            image = Image.open(io.BytesIO(pix.tobytes("png")))
            image.thumbnail((280, 235))
            self.preview_photo = ImageTk.PhotoImage(image)
            self.preview_canvas.create_image(150, 125, image=self.preview_photo, anchor="center")
            self.preview_canvas.create_text(150, 242, text=f"Page 1 of {doc.page_count}", fill=p["muted"], font=("DejaVu Sans", 8))
            doc.close()
        except Exception as exc:
            self.preview_canvas.create_text(150, 125, text=f"Preview unavailable\n{exc}", justify="center", fill=p["muted"])

    def preview_selected(self):
        path = self._selected_path()
        if path:
            self._render_preview(path)

    def _write_writer(self, writer, destination):
        destination = Path(destination)
        if destination.exists() and any(destination == p for p in self.files):
            raise ValueError("Choose an output filename different from the input PDFs.")
        with open(destination, "wb") as f:
            writer.write(f)

    def merge_pdfs(self):
        if len(self.files) < 2:
            messagebox.showinfo("Merge PDFs", "Add at least two PDF files to merge.")
            return
        output = filedialog.asksaveasfilename(title="Save merged PDF", defaultextension=".pdf", initialfile="merged.pdf", filetypes=[("PDF document", "*.pdf")])
        if not output:
            return
        writer = PdfWriter()
        try:
            for path in self.files:
                reader = PdfReader(str(path))
                if reader.is_encrypted:
                    result = reader.decrypt("")
                    if not result:
                        raise ValueError(f"'{path.name}' is password protected.")
                writer.append(reader, import_outline=self.bookmark_var.get())
            self._write_writer(writer, output)
            self._set_status(f"Merged {len(self.files)} PDFs → {Path(output).name}")
            messagebox.showinfo("Merge complete", f"Successfully merged {len(self.files)} PDFs.\n\nSaved to:\n{output}")
        except Exception as exc:
            messagebox.showerror("Merge failed", str(exc))
        finally:
            writer.close()

    def split_selected(self):
        path = self._selected_path()
        if not path:
            return
        folder = filedialog.askdirectory(title="Choose folder for split pages")
        if not folder:
            return
        try:
            reader = PdfReader(str(path))
            target = Path(folder)
            count = len(reader.pages)
            for index, page in enumerate(reader.pages, start=1):
                writer = PdfWriter()
                writer.add_page(page)
                out = target / f"{path.stem}_page_{index:03d}.pdf"
                with open(out, "wb") as f:
                    writer.write(f)
                writer.close()
            self._set_status(f"Split {path.name} into {count} page(s)")
            messagebox.showinfo("Split complete", f"Created {count} single-page PDFs in:\n{folder}")
        except Exception as exc:
            messagebox.showerror("Split failed", str(exc))

    def rotate_all_pages(self):
        path = self._selected_path()
        if not path:
            return
        output = filedialog.asksaveasfilename(title="Save rotated PDF", defaultextension=".pdf", initialfile=f"{path.stem}_rotated.pdf", filetypes=[("PDF document", "*.pdf")])
        if not output:
            return
        try:
            reader = PdfReader(str(path))
            writer = PdfWriter()
            for page in reader.pages:
                page.rotate(90)
                writer.add_page(page)
            self._write_writer(writer, output)
            writer.close()
            messagebox.showinfo("Rotation complete", f"Rotated all pages clockwise.\n\nSaved to:\n{output}")
        except Exception as exc:
            messagebox.showerror("Rotation failed", str(exc))

    def manage_pages(self):
        path = self._selected_path()
        if not path:
            return
        try:
            reader = PdfReader(str(path))
            pages = list(reader.pages)
        except Exception as exc:
            messagebox.showerror("Cannot open PDF", str(exc))
            return

        dialog = tk.Toplevel(self)
        dialog.title(f"Manage pages · {path.name}")
        dialog.geometry("520x520")
        dialog.transient(self)
        dialog.grab_set()
        p = self._palette()
        dialog.configure(bg=p["bg"])

        top = ttk.Frame(dialog, padding=16)
        top.pack(fill="both", expand=True)
        ttk.Label(top, text="Manage PDF pages", font=("DejaVu Sans", 16, "bold")).pack(anchor="w")
        ttk.Label(top, text="Select pages to delete or rotate. Use Ctrl/Shift for multi-select.", style="Muted.TLabel").pack(anchor="w", pady=(4, 12))

        frame = ttk.Frame(top)
        frame.pack(fill="both", expand=True)
        page_tree = ttk.Treeview(frame, columns=("page", "rotation", "size"), show="headings", selectmode="extended")
        for col, label, width in [("page", "Page", 80), ("rotation", "Rotation", 110), ("size", "Page dimensions", 220)]:
            page_tree.heading(col, text=label)
            page_tree.column(col, width=width, anchor="center")
        sy = ttk.Scrollbar(frame, orient="vertical", command=page_tree.yview)
        page_tree.configure(yscrollcommand=sy.set)
        page_tree.pack(side="left", fill="both", expand=True)
        sy.pack(side="right", fill="y")

        rotations = [int(pg.get("/Rotate", 0) or 0) for pg in pages]
        for i, pg in enumerate(pages):
            box = pg.mediabox
            page_tree.insert("", "end", iid=str(i), values=(i + 1, f"{rotations[i]}°", f"{float(box.width):.0f} × {float(box.height):.0f} pt"))

        btns = ttk.Frame(top)
        btns.pack(fill="x", pady=(12, 0))
        def rotate_selected():
            ids = page_tree.selection()
            if not ids:
                messagebox.showinfo("Rotate pages", "Select one or more pages.", parent=dialog)
                return
            for item in ids:
                i = int(item)
                pages[i].rotate(90)
                rotations[i] = (rotations[i] + 90) % 360
                page_tree.set(item, "rotation", f"{rotations[i]}°")
        def delete_selected():
            ids = page_tree.selection()
            if not ids:
                messagebox.showinfo("Delete pages", "Select one or more pages.", parent=dialog)
                return
            if len(ids) >= len(pages):
                messagebox.showwarning("Cannot delete all pages", "A PDF must contain at least one page.", parent=dialog)
                return
            for item in sorted((int(x) for x in ids), reverse=True):
                del pages[item]
                del rotations[item]
            for item in page_tree.get_children():
                page_tree.delete(item)
            for i, pg in enumerate(pages):
                box = pg.mediabox
                page_tree.insert("", "end", iid=str(i), values=(i + 1, f"{rotations[i]}°", f"{float(box.width):.0f} × {float(box.height):.0f} pt"))
        def save_copy():
            output = filedialog.asksaveasfilename(parent=dialog, title="Save edited PDF", defaultextension=".pdf", initialfile=f"{path.stem}_edited.pdf", filetypes=[("PDF document", "*.pdf")])
            if not output:
                return
            try:
                writer = PdfWriter()
                for pg in pages:
                    writer.add_page(pg)
                self._write_writer(writer, output)
                writer.close()
                messagebox.showinfo("Saved", f"Edited PDF saved to:\n{output}", parent=dialog)
                dialog.destroy()
            except Exception as exc:
                messagebox.showerror("Save failed", str(exc), parent=dialog)
        ttk.Button(btns, text="Rotate selected 90°", command=rotate_selected).pack(side="left")
        ttk.Button(btns, text="Delete selected", command=delete_selected).pack(side="left", padx=6)
        ttk.Button(btns, text="Save edited copy", style="Accent.TButton", command=save_copy).pack(side="right")


def main():
    app = PDFFusionApp()
    app.mainloop()


if __name__ == "__main__":
    main()
