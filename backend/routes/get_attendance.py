# backend/routes/get_attendance.py

from flask import request, jsonify

def get_attendance_routes(app, db):
    """
    Registers the /get_attendance route on the given Flask app.
    Fetches attendance records based on branch, specialization, subject and optional date range.
    """
    attendance_collection = db["attendance_records"]

    @app.route('/get_attendance', methods=['POST'])
    def get_attendance():
        try:
            data = request.get_json() or {}

            # required for filtering (frontend enforces these)
            branch = (data.get("branch") or "").strip()
            specialization = (data.get("specialization") or "").strip()
            subject = (data.get("subject") or "").strip()

            # optional date range
            from_date = data.get("from_date")  # expected format: "YYYY-MM-DD" (or whatever your DB uses)
            to_date = data.get("to_date")

            # basic validation: branch / specialization / subject expected
            if not branch:
                return jsonify({"error": "Branch is required."}), 400
            if not specialization:
                return jsonify({"error": "Specialization is required."}), 400
            if not subject:
                return jsonify({"error": "Subject is required."}), 400

            # Build MongoDB query dynamically
            query = {}

            # Use case-insensitive exact-match regex for string matching
            # (adjust if you prefer exact string equality)
            query["branch"] = {"$regex": f"^{branch}$", "$options": "i"}
            query["specialization"] = {"$regex": f"^{specialization}$", "$options": "i"}
            query["subject"] = {"$regex": f"^{subject}$", "$options": "i"}

            # Date handling:
            # - If your DB stores dates as ISO strings "YYYY-MM-DD" this will work.
            # - If dates are stored as actual Date objects, consider converting from_date/to_date
            #   to datetime and using them directly in the query.
            if from_date and to_date:
                query["date"] = {"$gte": from_date, "$lte": to_date}
            elif from_date:
                query["date"] = {"$gte": from_date}
            elif to_date:
                query["date"] = {"$lte": to_date}

            # Fetch matching records (exclude _id from response)
            records = list(attendance_collection.find(query, {"_id": 0}))

            if not records:
                return (
                    jsonify({
                        "message": "No attendance records found for the given branch / specialization / subject / date range.",
                        "criteria": {
                            "branch": branch,
                            "specialization": specialization,
                            "subject": subject,
                            "from_date": from_date,
                            "to_date": to_date
                        }
                    }),
                    404
                )

            return jsonify({
                "count": len(records),
                "records": records
            }), 200

        except Exception as e:
            # log exception in real app
            return jsonify({"error": "Server error: " + str(e)}), 500
