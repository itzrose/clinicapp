from flask import Flask, render_template, request, redirect, url_for, send_file
from pymongo import MongoClient
from bson import ObjectId
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

app = Flask(__name__)

# MongoDB Connection
client = MongoClient("mongodb+srv://itsvelankanni:Roshini2@cluster.7ptg2gp.mongodb.net/?retryWrites=true&w=majority&appName=Cluster")
db = client["clinicapp"]
patients_col = db["patients"]
visits_col = db["visits"]

@app.route("/")
def index():
    patients = list(patients_col.find())
    return render_template("index.html", patients=patients)

@app.route("/add_patient", methods=["GET", "POST"])
def add_patient():
    if request.method == "POST":
        data = {
            "name": request.form["name"],
            "age": request.form["age"],
            "gender": request.form["gender"],
            "contact": request.form["contact"]
        }
        patients_col.insert_one(data)
        return redirect(url_for("index"))
    return render_template("add_patient.html")

@app.route("/visit/<patient_id>", methods=["GET", "POST"])
def visit(patient_id):
    patient = patients_col.find_one({"_id": ObjectId(patient_id)})
    if request.method == "POST":
        visit_data = {
            "patient_id": patient_id,
            "symptoms": request.form["symptoms"],
            "diagnosis": request.form["diagnosis"],
            "prescription": request.form["prescription"]
        }
        visits_col.insert_one(visit_data)
        return redirect(url_for("index"))
    return render_template("visit.html", patient=patient)

@app.route("/prescription/<visit_id>")
def prescription(visit_id):
    visit = visits_col.find_one({"_id": ObjectId(visit_id)})
    patient = patients_col.find_one({"_id": ObjectId(visit["patient_id"])})
    return render_template("prescription.html", visit=visit, patient=patient)

@app.route("/prescription_pdf/<visit_id>")
def prescription_pdf(visit_id):
    visit = visits_col.find_one({"_id": ObjectId(visit_id)})
    patient = patients_col.find_one({"_id": ObjectId(visit["patient_id"])})

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)

    p.setFont("Helvetica-Bold", 16)
    p.drawString(200, 750, "Clinic Prescription")

    p.setFont("Helvetica", 12)
    p.drawString(50, 700, f"Patient Name: {patient['name']}")
    p.drawString(50, 680, f"Age: {patient['age']}  Gender: {patient['gender']}")
    p.drawString(50, 660, f"Contact: {patient['contact']}")
    p.drawString(50, 620, "Symptoms:")
    p.drawString(150, 620, visit["symptoms"])
    p.drawString(50, 600, "Diagnosis:")
    p.drawString(150, 600, visit["diagnosis"])
    p.drawString(50, 580, "Prescription:")
    p.drawString(150, 580, visit["prescription"])

    p.showPage()
    p.save()
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name="prescription.pdf", mimetype="application/pdf")

if __name__ == "__main__":
    app.run(debug=True)