# Tecre 175 Button Print Sheet Generator

A lightweight, offline Python GUI application for designing and laying out **1.75-inch round buttons** (built to official **Tecre Model 175** specifications) onto **8.5" × 11" US Letter** PDF sheets for standard home or office printers.

No subscriptions, browser tools, or paid layout software required.

---

## Features

* **Inkscape Master Template Exporter (`.svg`):** Generates a pre-configured `2.5" × 2.5"` Inkscape template in inches with locked cut and safe-zone rings, a `2.088"` clipping circle, and a toggleable `1.45"` curved-text path layer.
* **Single & Batch Layout Modes:**
  * **Single Design Mode:** Tiles 12 copies of a single artwork file onto one US Letter sheet.
  * **Batch Folder Mode:** Arranges a folder of multiple designs across one or more pages (12 buttons per sheet), with an optional setting to repeat designs and fill partial sheets.
* **Automatic Circular Cropping:** Applies a clean `2.088"` circular alpha mask to input images (`.png`, `.jpg`, `.jpeg`, `.webp`) so square corners never overlap cut boundaries.
* **Optional Cutting Guides:**
  * Faint `2.088"` circular borders around each button for manual scissor cutting.
  * Dashed horizontal and vertical strip-cutting lines in the page margins for quick slicing with a paper trimmer or feeding strips into a graphic punch.
* **Theme Toggle & Built-In Guide:** Switch between Light and Dark themes in real time, and view an in-app step-by-step Inkscape setup and export guide.

---

## Tecre Model 175 Specifications

| Measurement | Diameter | Purpose |
| :--- | :--- | :--- |
| **Outer Cut / Bleed Circle** | `2.088"` | Exact cut size (matches the Tecre Model 2088 graphic punch). Extend background art to this edge. |
| **Finished Button Face** | `1.750"` | Visible front diameter of the pressed button. |
| **Safe Printable Area** | `1.593"` | Keep all logos, faces, and straight text inside this ring so nothing curves over the shell rim. |
| **Curved-Text Path** | `1.450"` | Inset helper circle for wrapping text cleanly along the inside rim (`Text > Put on Path`). |

---

## Requirements

* **Python 3.8+**
* **Tkinter** (standard Python GUI toolkit)
* **ReportLab** (`reportlab`)
* **Pillow** (`Pillow`)

### Installation

#### Arch Linux / CachyOS (`pacman`)
```bash
sudo pacman -S python-reportlab python-pillow tk
```

#### Virtual Environment (`pip` — Linux / macOS / Windows)
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install reportlab pillow
```

---

## Usage

1. **Launch the application:**
   ```bash
   python button_sheet_gui.py
   ```
2. **Prepare Artwork in Inkscape (Optional):**
   * Click **Export Inkscape Template (`.svg`)** to generate a ready-to-use master template.
   * Place your artwork on the `Button Artwork` layer, clip it to the `2.088"` base circle (`Object > Clip > Set Clip`), and optionally attach rim text to the `1.45"` text path (`Text > Put on Path`).
   * Hide any guide layers before exporting, select your finished `2.088"` button, and export via **File > Export (`Ctrl+Shift+E`)** as a **300 DPI PNG**.
3. **Generate the Print Sheet:**
   * Choose **Single Design** (select one image) or **Batch Folder** (select a directory of images).
   * Configure your cutting guide checkboxes and click **Generate Print Sheet**.
4. **Print at Exact Scale:**
   * Open the generated PDF and print on standard 20–24 lb copy paper or thin presentation paper with scaling set to **Actual Size / 100%** (disable *Fit to Page*).

---

## License

This project is open source and available under the [MIT License](LICENSE).
