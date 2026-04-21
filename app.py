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

# Output sizes
FORMATS = {
    "square": (1080, 1080),
    "portrait": (1080, 1350),
    "story": (1080, 1920)
}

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

    dealers = os.listdir(dealer_path)
    return jsonify(dealers)

# ---------- GENERATE ----------
@app.route("/generate", methods=["POST"])
def generate():

    brand = request.form.get("brand")
    dealers = request.form.getlist("dealers")
    format_type = request.form.get("format")

    bg_file = request.files.get("background")

    # Save background
    bg_path = os.path.join(UPLOAD_FOLDER, bg_file.filename)
    bg_file.save(bg_path)

    base = Image.open(bg_path).convert("RGBA")

    # Resize without distortion
    target_size = FORMATS[format_type]
    base.thumbnail(target_size)

    canvas = Image.new("RGBA", target_size, (255,255,255,255))
    canvas.paste(base, ((target_size[0]-base.width)//2, (target_size[1]-base.height)//2))

    outputs = []

    for dealer in dealers:

        img = canvas.copy()

        panel_path = f"{BASE_PATH}/{brand}/{dealer}/template.png"
        logo_path = f"{BASE_PATH}/{brand}/{dealer}/logo-dark.png"

        if not os.path.exists(panel_path):
            print("Missing panel:", panel_path)
            continue

        panel = Image.open(panel_path).convert("RGBA")

        # 🔥 smart scaling
        panel.thumbnail((img.width * 0.9, img.height * 0.25))

        # bottom center
        img.paste(panel, ((img.width - panel.width)//2, img.height - panel.height - 30), panel)

        # 🔥 logo auto place
        if os.path.exists(logo_path):
            logo = Image.open(logo_path).convert("RGBA")
            logo.thumbnail((200,200))

            img.paste(logo, (img.width - logo.width - 20, 20), logo)

        filename = f"{dealer}_{uuid.uuid4().hex}.png"
        save_path = os.path.join(OUTPUT_FOLDER, filename)
        img.save(save_path)
        outputs.append(save_path)

    # ZIP
    zip_path = os.path.join(OUTPUT_FOLDER, "creatives.zip")
    with zipfile.ZipFile(zip_path, "w") as z:
        for f in outputs:
            z.write(f, os.path.basename(f))

    return send_file(zip_path, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)