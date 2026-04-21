from flask import Flask, render_template, request, redirect, session, send_file, jsonify
from PIL import Image
import os, zipfile, uuid

app = Flask(__name__)
app.secret_key = "secret123"

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"
BASE_PATH = "static/assets/panels"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

FORMATS = {
    "square": (1080, 1080),
    "portrait": (1080, 1350),
    "story": (1080, 1920)
}

# ---------- HELPERS ----------

def trim_transparent(img):
    bbox = img.getbbox()
    return img.crop(bbox) if bbox else img


def get_brightness(image, region):
    crop = image.crop(region)
    grayscale = crop.convert("L")
    pixels = list(grayscale.getdata())
    return sum(pixels) / len(pixels)


# ---------- LOGIN ----------

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin123":
            session["user"] = "admin"
            return redirect("/dashboard")
    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    brands = os.listdir(BASE_PATH)
    return render_template("index.html", brands=brands)


# ---------- GET DEALERS ----------

@app.route("/get_dealers", methods=["POST"])
def get_dealers():
    brand = request.json.get("brand")
    dealer_path = os.path.join(BASE_PATH, brand)

    if not os.path.exists(dealer_path):
        return jsonify([])

    return jsonify(os.listdir(dealer_path))


# ---------- GENERATE ----------

@app.route("/generate", methods=["POST"])
def generate():

    brand = request.form.get("brand")
    dealers = request.form.getlist("dealers")
    format_type = request.form.get("format")

    bg_file = request.files.get("background")

    bg_path = os.path.join(UPLOAD_FOLDER, bg_file.filename)
    bg_file.save(bg_path)

    target_size = FORMATS[format_type]

    base = Image.open(bg_path).convert("RGBA")

    # 🔥 FIX 1: NO CROPPING
    base.thumbnail(target_size, Image.LANCZOS)

    canvas = Image.new("RGBA", target_size, (255, 255, 255, 255))

    # 🔥 FIX 2: SMART POSITION (shift upward)
    x = (target_size[0] - base.width) // 2
    y = int((target_size[1] - base.height) * 0.2)

    canvas.paste(base, (x, y))

    outputs = []

    for dealer in dealers:

        img = canvas.copy()

        panel_path = f"{BASE_PATH}/{brand}/{dealer}/template.png"
        logo_dark_path = f"{BASE_PATH}/{brand}/{dealer}/logo-dark.png"
        logo_light_path = f"{BASE_PATH}/{brand}/{dealer}/logo-light.png"

        if not os.path.exists(panel_path):
            print("Missing panel:", panel_path)
            continue

        # ---------- PANEL ----------
        panel = Image.open(panel_path).convert("RGBA")
        panel = trim_transparent(panel)

        panel_width = int(img.width * 0.75)
        scale = panel_width / panel.width
        panel_height = int(panel.height * scale)

        panel = panel.resize((panel_width, panel_height), Image.LANCZOS)

        panel_x = (img.width - panel.width) // 2
        panel_y = img.height - panel.height

        img.paste(panel, (panel_x, panel_y), panel)

        # ---------- SMART LOGO ----------
        # Check brightness in top-right region
        region = (
            int(img.width * 0.7),
            0,
            img.width,
            int(img.height * 0.2)
        )

        brightness = get_brightness(img, region)

        if brightness > 150:
            logo_path = logo_dark_path   # light bg → dark logo
        else:
            logo_path = logo_light_path  # dark bg → white logo

        if os.path.exists(logo_path):
            logo = Image.open(logo_path).convert("RGBA")
            logo = trim_transparent(logo)

            logo_width = int(img.width * 0.16)
            scale = logo_width / logo.width
            logo_height = int(logo.height * scale)

            logo = logo.resize((logo_width, logo_height), Image.LANCZOS)

            padding = int(img.width * 0.025)

            logo_x = img.width - logo.width - padding
            logo_y = padding

            img.paste(logo, (logo_x, logo_y), logo)

        # ---------- SAVE ----------
        filename = f"{dealer}_{uuid.uuid4().hex}.png"
        save_path = os.path.join(OUTPUT_FOLDER, filename)
        img.save(save_path)
        outputs.append(save_path)

    # ---------- ZIP ----------
    zip_path = os.path.join(OUTPUT_FOLDER, "creatives.zip")
    with zipfile.ZipFile(zip_path, "w") as z:
        for f in outputs:
            z.write(f, os.path.basename(f))

    return send_file(zip_path, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
