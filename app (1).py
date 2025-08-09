from flask import Flask, render_template, request
from pert_utils import run_pert_from_csv
import os

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # Handle uploaded file
        file = request.files.get("file")
        if file:
            filepath = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(filepath)

            # Run PERT logic on the uploaded file
            chart_path, critical_path, duration, normal_paths = run_pert_from_csv(filepath)
            return render_template("index.html", image=chart_path, critical=critical_path, duration=duration, normal_paths=normal_paths)

            


    return render_template("index.html")
    
if __name__ == "__main__":
    app.run(debug=True)
