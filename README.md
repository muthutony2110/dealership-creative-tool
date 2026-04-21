# Dealership Creative Automation Tool

## Overview

This project is a web-based automation tool that generates dealership creatives by combining:

* Background image
* Dealership panel
* Logo (auto-selected)

It supports bulk creative generation with proper alignment, scaling, and minimal manual effort.

---

## Features

* Dynamic Brand → Dealer mapping (auto-loaded from folders)
* Multi-select dealership support (bulk processing)
* Background image upload (JPG / PNG)
* Automatic panel placement (template-based)
* Auto logo alignment (top-right positioning)
* Smart scaling (no distortion, maintains aspect ratio)
* Multiple output formats:

  * 1080 × 1080 (Instagram Post)
  * 1080 × 1350 (Portrait Post)
  * 1080 × 1920 (Story)
* Bulk image generation
* ZIP download of all generated creatives

---

## Tech Stack

* Backend: Python (Flask)
* Frontend: HTML, CSS, JavaScript
* Image Processing: Pillow (PIL)

---

## Setup Instructions

1. Clone or download the project

2. Install dependencies:

```
pip install -r requirements.txt
```

3. Run the application:

```
python app.py
```

4. Open in browser:

```
http://127.0.0.1:5000/
```

---

## Login Credentials

Username: admin
Password: admin123

---

## Folder Structure

```
dealership-creative-tool/
│
├── app.py
├── requirements.txt
├── README.md
├── database.sql
│
├── static/
│   ├── css/
│   ├── js/
│   └── assets/
│       └── panels/
│           ├── VW-dealers/
│           ├── Tata-dealers/
│
├── templates/
│   ├── login.html
│   └── index.html
│
├── uploads/
└── outputs/
```

---

## Asset Usage

Each dealership folder contains:

* `template.png` → Dealership panel
* `template1.png` → Alternate panel (optional)
* `logo-dark.png` → Default logo used
* `logo-light.png` → Optional alternate logo

Example:

```
static/assets/panels/VW-dealers/VW-Apple/
```

---

## Automation Implemented

* Dynamic loading of brands and dealers from folder structure
* Smart image scaling using `thumbnail()` (no distortion)
* Auto alignment of dealership panel (bottom center)
* Auto alignment of logo (top-right)
* Batch processing for multiple dealerships
* Consistent spacing and layout across all outputs

---

## How It Works

1. Select a brand
2. Choose one or more dealerships
3. Select output format
4. Upload background image
5. Click "Generate Creatives"

The system:

* Combines background + panel + logo
* Generates creatives for each selected dealer
* Packages outputs into a ZIP file for download

---

## Notes

* Ensure each dealer folder contains:

  * `template.png`
  * `logo-dark.png`
* Background images should be high quality for best results
* Outputs are saved temporarily in `/outputs` and downloaded as ZIP

---

## Submission Details

* Project submitted as ZIP file
* Includes all source code, assets, and configuration
* README contains setup and usage instructions
* SQL file included for structure reference
