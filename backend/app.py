from flask import Flask, jsonify, render_template
import pandas as pd
from flask_cors import CORS
import argparse
from database import get_database
from routes.register_student import register_student_routes
from routes.take_attendance import take_attendance_routes
from routes.get_attendance import get_attendance_routes

app = Flask(__name__, static_folder='frontend/static', template_folder='frontend')
CORS(app)  # Enable CORS

# ------------------ MongoDB Setup ------------------
db = get_database()

# ------------------ Register Routes ------------------
register_student_routes(app, db)
take_attendance_routes(app)
get_attendance_routes(app, db)

# ------------------ Main Route ------------------
@app.route('/')
def index():
    # Fetch attendance data directly from MongoDB
    attendance_collection = db["attendance_records"]
    records = list(attendance_collection.find({}, {"_id": 0}))

    if not records:
        table_html = "<p>No attendance records found.</p>"
    else:
        df = pd.DataFrame(records)
        table_html = df.to_html(classes='table table-striped', index=False)

    return render_template('index.html', table_html=table_html)


# ------------------ Entry Point ------------------
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Smart Attendance System API')
    args = parser.parse_args()
    app.run(debug=True, port=5000)
