# Chunk 1 of 5: Imports & Page Layout Constants
import os
import math
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from PIL import Image, ImageDraw

CUT_DIAMETER_IN = 2.088
SAFE_DIAMETER_IN = 1.593
COLS = 3
ROWS = 4
PER_PAGE = COLS * ROWS

PAGE_WIDTH, PAGE_HEIGHT = letter
BUTTON_SIZE = CUT_DIAMETER_IN * inch
GAP_X = 0.45 * inch
GAP_Y = 0.42 * inch

TOTAL_GRID_W = (COLS * BUTTON_SIZE) + ((COLS - 1) * GAP_X)
TOTAL_GRID_H = (ROWS * BUTTON_SIZE) + ((ROWS - 1) * GAP_Y)
MARGIN_X = (PAGE_WIDTH - TOTAL_GRID_W) / 2
MARGIN_Y = (PAGE_HEIGHT - TOTAL_GRID_H) / 2

# Chunk 2 of 5: Inkscape SVG Master Template Generator
def generate_inkscape_svg_template(svg_path, show_text_ring=False):
    canvas_size = 2.5
    center = canvas_size / 2.0
    cut_radius = CUT_DIAMETER_IN / 2.0
    safe_radius = SAFE_DIAMETER_IN / 2.0
    text_path_radius = 1.45 / 2.0

    text_ring_style = (
        "fill:none;stroke:#999999;stroke-width:0.008;stroke-dasharray:0.025,0.02"
        if show_text_ring
        else "fill:none;stroke:none"
    )

    # Safe XML Namespace Construction
    ns_svg = "http://" + "www.w3.org/2000/svg"
    ns_ink = "http://" + "www.inkscape.org/namespaces/inkscape"
    ns_sod = "http://" + "sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"

    svg_content = f"""<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg
   width="{canvas_size}in"
   height="{canvas_size}in"
   viewBox="0 0 {canvas_size} {canvas_size}"
   version="1.1"
   id="tecre_175_template"
   xmlns="{ns_svg}"
   xmlns:inkscape="{ns_ink}"
   xmlns:sodipodi="{ns_sod}">

  <sodipodi:namedview
     id="namedview1"
     pagecolor="#ffffff"
     bordercolor="#666666"
     borderopacity="1.0"
     inkscape:document-units="in"
     showgrid="false" />
  <g
     inkscape:label="Button Artwork"
     inkscape:groupmode="layer"
     id="layer_artwork">
    <circle
       style="fill:#f0f4f8;stroke:none"
       id="clip_circle_2_088in"
       cx="{center}"
       cy="{center}"
       r="{cut_radius}" />
  </g>
  <g
     inkscape:label="Curved Text Path (Hide Before Export)"
     inkscape:groupmode="layer"
     id="layer_text_path">
    <circle
       style="{text_ring_style}"
       id="curved_text_path_1_45in"
       cx="{center}"
       cy="{center}"
       r="{text_path_radius}" />
  </g>
  <g
     inkscape:label="Guides (Hide Before Export)"
     inkscape:groupmode="layer"
     id="layer_guides"
     sodipodi:insensitive="true">
    <circle
       style="fill:none;stroke:#ff0000;stroke-width:0.01"
       id="guide_cut_2_088in"
       cx="{center}"
       cy="{center}"
       r="{cut_radius}" />
    <circle
       style="fill:none;stroke:#0066ff;stroke-width:0.01;stroke-dasharray:0.03,0.02"
       id="guide_safe_1_593in"
       cx="{center}"
       cy="{center}"
       r="{safe_radius}" />
  </g>
</svg>
"""
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_content)

# Chunk 3 of 5: Image Gathering, Circular Masking & PDF Builder
def get_image_list(input_path, fill_partial):
    valid_exts = (".png", ".jpg", ".jpeg", ".webp")

    if os.path.isfile(input_path):
        return [input_path] * PER_PAGE

    if os.path.isdir(input_path):
        files = sorted([
            os.path.join(input_path, f)
            for f in os.listdir(input_path)
            if f.lower().endswith(valid_exts) and not f.startswith("_temp_")
        ])
        if not files:
            return []

        if fill_partial and len(files) % PER_PAGE != 0:
            needed = PER_PAGE - (len(files) % PER_PAGE)
            for i in range(needed):
                files.append(files[i % len(files)])
        return files

    return []

def prepare_circular_png(input_path, temp_path):
    img = Image.open(input_path).convert("RGBA")
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    size = min(img.size)

    left = (img.width - size) // 2
    top = (img.height - size) // 2
    img = img.crop((left, top, left + size, top + size))

    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)
    img.putalpha(mask)

    img.save(temp_path, "PNG")

def build_pdf(input_path, output_pdf, draw_circle, draw_strips, fill_partial):
    image_files = get_image_list(input_path, fill_partial)
    if not image_files:
        raise ValueError("No valid PNG/JPG images found at the selected path.")

    c = canvas.Canvas(output_pdf, pagesize=letter)
    c.setTitle("Tecre 175 Button Print Sheet")

    temp_cache = {}
    total_pages = math.ceil(len(image_files) / PER_PAGE)

    try:
        for page_idx in range(total_pages):
            if page_idx > 0:
                c.showPage()

            if draw_strips:
                c.setStrokeColorRGB(0.8, 0.8, 0.8)
                c.setLineWidth(0.5)
                c.setDash(3, 3)

                for col in range(1, COLS):
                    line_x = MARGIN_X + (col * BUTTON_SIZE) + ((col - 0.5) * GAP_X)
                    c.line(line_x, 0.25 * inch, line_x, PAGE_HEIGHT - 0.25 * inch)

                for row in range(1, ROWS):
                    line_y = MARGIN_Y + (row * BUTTON_SIZE) + ((row - 0.5) * GAP_Y)
                    c.line(0.25 * inch, line_y, PAGE_WIDTH - 0.25 * inch, line_y)

                c.setDash()

            page_items = image_files[page_idx * PER_PAGE : (page_idx + 1) * PER_PAGE]

            for slot_idx, img_path in enumerate(page_items):
                row = slot_idx // COLS
                col = slot_idx % COLS

                if img_path not in temp_cache:
                    temp_name = f"_temp_masked_{len(temp_cache)}.png"
                    prepare_circular_png(img_path, temp_name)
                    temp_cache[img_path] = temp_name

                x = MARGIN_X + col * (BUTTON_SIZE + GAP_X)
                y = PAGE_HEIGHT - MARGIN_Y - ((row + 1) * BUTTON_SIZE) - (row * GAP_Y)

                c.drawImage(
                    temp_cache[img_path],
                    x,
                    y,
                    width=BUTTON_SIZE,
                    height=BUTTON_SIZE,
                    mask="auto"
                )

                if draw_circle:
                    c.setStrokeColorRGB(0.65, 0.65, 0.65)
                    c.setLineWidth(0.5)
                    center_x = x + (BUTTON_SIZE / 2)
                    center_y = y + (BUTTON_SIZE / 2)
                    c.circle(center_x, center_y, BUTTON_SIZE / 2, stroke=1, fill=0)

        c.save()
        return len(image_files), total_pages

    finally:
        for temp_file in temp_cache.values():
            if os.path.exists(temp_file):
                os.remove(temp_file)

def open_file_default(filepath):
    if sys.platform.startswith("linux"):
        subprocess.Popen(["xdg-open", filepath])
    elif sys.platform == "darwin":
        subprocess.Popen(["open", filepath])
    elif os.name == "nt":
        os.startfile(filepath)

# Chunk 4 of 5: Theme Toggle & Professional Main Window UI
THEMES = {
    "dark": {
        "bg": "#1e1e2e",
        "panel": "#282a36",
        "input": "#313244",
        "fg": "#f8f8f2",
        "muted": "#a6adc8",
        "disabled": "#6c7086",
        "accent": "#3b82f6",
        "accent_active": "#2563eb",
        "btn": "#3b3e52",
        "btn_active": "#4b4f68",
        "border": "#45475a"
    },
    "light": {
        "bg": "#f3f4f6",
        "panel": "#ffffff",
        "input": "#ffffff",
        "fg": "#111827",
        "muted": "#4b5563",
        "disabled": "#9ca3af",
        "accent": "#2563eb",
        "accent_active": "#1d4ed8",
        "btn": "#e5e7eb",
        "btn_active": "#d1d5db",
        "border": "#cbd5e1"
    }
}

class ButtonSheetApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tecre 175 Button Sheet Generator")
        self.root.minsize(585,560)

        self.is_dark = False
        self.text_ring_mode_var = tk.StringVar(value="invisible")
        self.mode_var = tk.StringVar(value="single")
        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar(value=os.path.join(os.getcwd(), "tecre_175_sheet.pdf"))

        self.cut_circle_var = tk.BooleanVar(value=True)
        self.strip_guides_var = tk.BooleanVar(value=True)
        self.fill_partial_var = tk.BooleanVar(value=False)
        self.auto_open_var = tk.BooleanVar(value=True)

        self.build_ui()
        self.apply_theme()

    def get_theme(self):
        return THEMES["dark" if self.is_dark else "light"]

    def toggle_theme(self):
        self.is_dark = not self.is_dark
        self.apply_theme()

    def apply_theme(self):
        t = self.get_theme()
        self.root.configure(bg=t["bg"])

        for frame in (self.header_bar, self.in_frame, self.out_frame):
            frame.configure(bg=t["bg"])

        self.btn_row.configure(bg=t["panel"])

        for lbl in (self.header_lbl, self.in_lbl, self.out_lbl):
            lbl.configure(bg=t["bg"], fg=t["fg"])

        for lf in (self.tpl_frame, self.mode_frame, self.opt_frame):
            lf.configure(bg=t["panel"], fg=t["muted"], highlightbackground=t["border"])

        for w in (self.r_inv, self.r_vis, self.r_single, self.r_folder,
                  self.c_circle, self.c_strips, self.c_open):
            w.configure(
                bg=t["panel"],
                fg=t["fg"],
                activebackground=t["panel"],
                activeforeground=t["fg"],
                selectcolor=t["input"]
            )

        self.fill_chk.configure(
            bg=t["panel"],
            fg=t["fg"],
            activebackground=t["panel"],
            activeforeground=t["fg"],
            selectcolor=t["input"],
            disabledforeground=t["disabled"]
        )

        for entry in (self.in_entry, self.out_entry):
            entry.configure(
                bg=t["input"],
                fg=t["fg"],
                insertbackground=t["fg"],
                highlightbackground=t["border"]
            )

        for btn in (self.btn_tpl, self.btn_help, self.btn_in, self.btn_out, self.theme_btn):
            btn.configure(
                bg=t["btn"],
                fg=t["fg"],
                activebackground=t["btn_active"],
                activeforeground=t["fg"]
            )

        self.theme_btn.configure(text="Theme: Dark" if self.is_dark else "Theme: Light")

        self.gen_btn.configure(
            bg=t["accent"],
            fg="#ffffff",
            activebackground=t["accent_active"],
            activeforeground="#ffffff"
        )

    def build_ui(self):
        pad = {"padx": 14, "pady": 6}

        self.header_bar = tk.Frame(self.root)
        self.header_bar.pack(fill="x", padx=14, pady=(12, 4))

        self.header_lbl = tk.Label(
            self.header_bar,
            text='Tecre 175 (1.75" Button / 2.088" Cut) Print Sheet Generator',
            font=("sans-serif", 11, "bold")
        )
        self.header_lbl.pack(side="left")

        self.theme_btn = tk.Button(
            self.header_bar,
            text="Theme: Light",
            font=("sans-serif", 8, "bold"),
            relief="flat",
            bd=0,
            padx=9,
            pady=3,
            cursor="hand2",
            command=self.toggle_theme
        )
        self.theme_btn.pack(side="right")

        self.tpl_frame = tk.LabelFrame(
            self.root,
            text="Artwork Template Preparation (Optional)",
            padx=10,
            pady=8,
            highlightthickness=1
        )
        self.tpl_frame.pack(fill="x", **pad)

        self.btn_row = tk.Frame(self.tpl_frame)
        self.btn_row.pack(fill="x", pady=(0, 6))

        self.btn_tpl = tk.Button(
            self.btn_row,
            text="Export Inkscape Template (.svg)",
            relief="flat",
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.create_template_action
        )
        self.btn_tpl.pack(side="left", padx=(0, 8))

        self.btn_help = tk.Button(
            self.btn_row,
            text="Setup & Export Guide",
            relief="flat",
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.show_instructions_window
        )
        self.btn_help.pack(side="left")

        self.r_inv = tk.Radiobutton(
            self.tpl_frame,
            text='1.45" Text Path: Hidden stroke (non-printing; compatible with Text > Put on Path)',
            variable=self.text_ring_mode_var,
            value="invisible",
            highlightthickness=0
        )
        self.r_inv.pack(anchor="w")

        self.r_vis = tk.Radiobutton(
            self.tpl_frame,
            text='1.45" Text Path: Visible dashed guide (placed on a separate layer for removal)',
            variable=self.text_ring_mode_var,
            value="visible",
            highlightthickness=0
        )
        self.r_vis.pack(anchor="w")

        self.mode_frame = tk.LabelFrame(
            self.root,
            text="1. Layout Mode",
            padx=10,
            pady=8,
            highlightthickness=1
        )
        self.mode_frame.pack(fill="x", **pad)

        self.r_single = tk.Radiobutton(
            self.mode_frame,
            text="Single Design (Tile 12 copies per US Letter sheet)",
            variable=self.mode_var,
            value="single",
            highlightthickness=0,
            command=self.on_mode_change
        )
        self.r_single.pack(anchor="w")

        self.r_folder = tk.Radiobutton(
            self.mode_frame,
            text="Batch Folder (Arrange multiple designs at 12 per sheet)",
            variable=self.mode_var,
            value="folder",
            highlightthickness=0,
            command=self.on_mode_change
        )
        self.r_folder.pack(anchor="w")

        self.in_frame = tk.Frame(self.root)
        self.in_frame.pack(fill="x", **pad)

        self.in_lbl = tk.Label(self.in_frame, text="Source:", width=9, anchor="w")
        self.in_lbl.pack(side="left")
        self.in_entry = tk.Entry(self.in_frame, textvariable=self.input_var, relief="flat", highlightthickness=1)
        self.in_entry.pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=3)
        self.btn_in = tk.Button(
            self.in_frame, text="Browse...", width=10, relief="flat", bd=0, pady=4, cursor="hand2",
            command=self.browse_input
        )
        self.btn_in.pack(side="right")

        self.out_frame = tk.Frame(self.root)
        self.out_frame.pack(fill="x", **pad)

        self.out_lbl = tk.Label(self.out_frame, text="Output PDF:", width=9, anchor="w")
        self.out_lbl.pack(side="left")
        self.out_entry = tk.Entry(self.out_frame, textvariable=self.output_var, relief="flat", highlightthickness=1)
        self.out_entry.pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=3)
        self.btn_out = tk.Button(
            self.out_frame, text="Save As...", width=10, relief="flat", bd=0, pady=4, cursor="hand2",
            command=self.browse_output
        )
        self.btn_out.pack(side="right")

        self.opt_frame = tk.LabelFrame(
            self.root,
            text="2. Cutting & Output Options",
            padx=10,
            pady=8,
            highlightthickness=1
        )
        self.opt_frame.pack(fill="x", **pad)

        self.c_circle = tk.Checkbutton(
            self.opt_frame,
            text='Include 2.088" outer cut-line border (for manual cutting)',
            variable=self.cut_circle_var,
            highlightthickness=0
        )
        self.c_circle.pack(anchor="w")

        self.c_strips = tk.Checkbutton(
            self.opt_frame,
            text="Include dashed strip-cutting guides in page margins",
            variable=self.strip_guides_var,
            highlightthickness=0
        )
        self.c_strips.pack(anchor="w")

        self.fill_chk = tk.Checkbutton(
            self.opt_frame,
            text="Repeat designs to fill remaining slots on incomplete sheets",
            variable=self.fill_partial_var,
            state="disabled",
            highlightthickness=0
        )
        self.fill_chk.pack(anchor="w")

        self.c_open = tk.Checkbutton(
            self.opt_frame,
            text="Open generated PDF upon completion",
            variable=self.auto_open_var,
            highlightthickness=0
        )
        self.c_open.pack(anchor="w")

        self.gen_btn = tk.Button(
            self.root,
            text="Generate Print Sheet",
            font=("sans-serif", 10, "bold"),
            relief="flat",
            bd=0,
            pady=7,
            cursor="hand2",
            command=self.run_generation
        )
        self.gen_btn.pack(fill="x", padx=14, pady=(10, 12))

# Chunk 5 of 5: Scrollable Setup Guide & Event Handlers
    def create_template_action(self):
        svg_path = filedialog.asksaveasfilename(
            title="Export Inkscape Master Template",
            initialfile="tecre_175_master_template.svg",
            defaultextension=".svg",
            filetypes=[("Inkscape SVG", "*.svg")]
        )
        if not svg_path:
            return

        try:
            generate_inkscape_svg_template(
                svg_path,
                show_text_ring=(self.text_ring_mode_var.get() == "visible")
            )
            if messagebox.askyesno(
                "Template Exported",
                f"Inkscape template saved to:\n{svg_path}\n\n"
                'Includes locked 2.088" cut and 1.593" safe-zone guides.\n'
                "Open the template now?"
            ):
                open_file_default(svg_path)
        except Exception as e:
            messagebox.showerror("Export Error", f"Unable to create SVG template:\n{e}")

    def show_instructions_window(self):
        t = self.get_theme()
        win = tk.Toplevel(self.root)
        win.title("Tecre 175 Inkscape Setup & Export Guide")
        win.geometry("560x400")
        win.configure(bg=t["bg"])

        top_bar = tk.Frame(win, bg=t["bg"])
        top_bar.pack(fill="x", padx=12, pady=(10, 4))

        tk.Label(
            top_bar,
            text="Inkscape Setup & Export Guide",
            font=("sans-serif", 10, "bold"),
            bg=t["bg"],
            fg=t["fg"]
        ).pack(side="left")

        tk.Label(
            top_bar,
            text="Scroll to view all steps ↓",
            font=("sans-serif", 9, "italic"),
            bg=t["bg"],
            fg=t["muted"]
        ).pack(side="right")

        text_frame = tk.Frame(
            win,
            bg=t["panel"],
            highlightbackground=t["border"],
            highlightthickness=1
        )
        text_frame.pack(fill="both", expand=True, padx=12, pady=4)

        scrollbar = tk.Scrollbar(
            text_frame,
            orient="vertical",
            width=16,
            bg=t["btn"],
            troughcolor=t["bg"],
            activebackground=t["accent"],
            relief="flat"
        )
        scrollbar.pack(side="right", fill="y")

        txt = tk.Text(
            text_frame,
            wrap="word",
            padx=12,
            pady=10,
            font=("sans-serif", 9),
            bg=t["panel"],
            fg=t["fg"],
            relief="flat",
            yscrollcommand=scrollbar.set
        )
        txt.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=txt.yview)

        def _on_mousewheel(event):
            if event.num == 4:
                txt.yview_scroll(-2, "units")
            elif event.num == 5:
                txt.yview_scroll(2, "units")
            else:
                txt.yview_scroll(int(-1 * (event.delta / 120)), "units")

        txt.bind("<MouseWheel>", _on_mousewheel)
        txt.bind("<Button-4>", _on_mousewheel)
        txt.bind("<Button-5>", _on_mousewheel)

        # Chunk 5 Fix: Add Template Ring & Base Circle Reference to Instructions
        instructions = (
            'TECRE 175 (1.75" BUTTON) INKSCAPE WORKFLOW\n'
            "==================================================\n\n"
            "TEMPLATE RINGS & OBJECTS REFERENCE\n"
            '  • Outer Red Solid Ring (2.088"): Cut and bleed boundary. Extend\n'
            "    backgrounds or patterns to this line so color wraps cleanly around\n"
            "    the metal shell without showing white paper edges.\n"
            '  • Inner Blue Dashed Ring (1.593"): Safe printable face area. Keep all\n'
            '    logos, faces, and straight text inside so they sit flat on the 1.75"\n'
            "    button face without curving over the rim.\n"
            '  • Innermost Gray Ring (1.45"): Curved-text path (hidden or dashed).\n'
            "    Slightly inset from the safe zone so curved rim text does not spill\n"
            "    over the button edge.\n"
            '  • Light-Gray Base Circle (2.088"): Located on the Button Artwork layer\n'
            "    for auto-cropping images with Object > Clip > Set Clip.\n\n"
            "1. OPEN THE MASTER TEMPLATE\n"
            "   • Select 'Export Inkscape Template (.svg)' and open the file in Inkscape.\n\n"
            "2. PLACE & CLIP ARTWORK\n"
            "   • Ensure the 'Button Artwork' layer is active (Guides layer is locked).\n"
            '   • Position your graphic over the 2.088" light-gray base circle.\n'
            '   • Select both your graphic and the 2.088" base circle, then choose:\n'
            "     Object > Clip > Set Clip.\n\n"
            "3. ADD CURVED TEXT (OPTIONAL)\n"
            "   • Create your text using the Text tool (T).\n"
            '   • Select both the text object and the 1.45" inner path.\n'
            "   • Choose Text > Put on Path, then rotate the path to align the text.\n"
            "   • If using the visible dashed guide, hide the 'Curved Text Path'\n"
            "     layer in Layers and Objects (Ctrl+Shift+L) prior to export.\n\n"
            "4. EXPORT ARTWORK FOR PRINTING\n"
            "   • Hide the 'Guides (Hide Before Export)' layer.\n"
            '   • Select the completed 2.088" button artwork.\n'
            "   • Open File > Export (Ctrl+Shift+E), select 'Selection', set DPI\n"
            "     to 300, and export as a PNG file.\n"
            "   • Select the exported PNG (or folder) in this application to generate\n"
            "     a 100%-scale US Letter print sheet."
        )

        txt.insert("1.0", instructions)
        txt.config(state="disabled")

        close_btn = tk.Button(
            win,
            text="Close",
            width=14,
            bg=t["btn"],
            fg=t["fg"],
            activebackground=t["btn_active"],
            activeforeground=t["fg"],
            relief="flat",
            bd=0,
            pady=4,
            cursor="hand2",
            command=win.destroy
        )
        close_btn.pack(pady=(6, 10))

    def on_mode_change(self):
        self.input_var.set("")
        if self.mode_var.get() == "folder":
            self.fill_chk.config(state="normal")
        else:
            self.fill_chk.config(state="disabled")
    def browse_input(self):
        if self.mode_var.get() == "single":
            path = filedialog.askopenfilename(
                title="Select Button Artwork",
                filetypes=[
                    ("Image Files", "*.png"),
                    ("Image Files", "*.PNG"),
                    ("Image Files", "*.jpg"),
                    ("Image Files", "*.JPG"),
                    ("Image Files", "*.jpeg"),
                    ("Image Files", "*.JPEG"),
                    ("Image Files", "*.webp"),
                    ("Image Files", "*.WEBP"),
                    ("All Files", "*")
                ]
            )


        else:
            path = filedialog.askdirectory(title="Select Artwork Folder")

        if path:
            self.input_var.set(path)
            base_name = os.path.splitext(os.path.basename(path.rstrip("/\\")))[0]
            out_dir = os.path.dirname(path) if os.path.isfile(path) else path
            self.output_var.set(os.path.join(out_dir, f"{base_name}_sheet.pdf"))

    def browse_output(self):
        path = filedialog.asksaveasfilename(
            title="Save Print Sheet As",
            defaultextension=".pdf",
            filetypes=[("PDF Document", "*.pdf")]
        )
        if path:
            self.output_var.set(path)

    def run_generation(self):
        in_path = self.input_var.get().strip()
        out_path = self.output_var.get().strip()

        if not in_path or not os.path.exists(in_path):
            messagebox.showwarning("Invalid Source", "Please select a valid artwork file or directory.")
            return

        if not out_path:
            messagebox.showwarning("Invalid Output Path", "Please specify a valid destination for the output PDF.")
            return

        try:
            count, pages = build_pdf(
                input_path=in_path,
                output_pdf=out_path,
                draw_circle=self.cut_circle_var.get(),
                draw_strips=self.strip_guides_var.get(),
                fill_partial=self.fill_partial_var.get()
            )
            messagebox.showinfo(
                "Generation Complete",
                f"Placed {count} buttons across {pages} page(s).\n\nOutput saved to:\n{out_path}"
            )
            if self.auto_open_var.get():
                open_file_default(out_path)

        except Exception as e:
            messagebox.showerror("Generation Error", f"Failed to generate print sheet:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ButtonSheetApp(root)
    root.mainloop()
