from flask import Blueprint, request, jsonify
from backend.models.complaint import Complaint
from backend.database import db
from backend.utils.ai_triage import classify

complaints_bp = Blueprint("complaints", __name__)


@complaints_bp.route("/complaint", methods=["POST"])
def submit_complaint():
    data = request.get_json()
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Complaint text cannot be empty."}), 422

    complaint = Complaint(
        text=text,
        train_number=data.get("train_number"),
        coach_number=data.get("coach_number"),
        pnr=data.get("pnr"),
        status="Pending",
    )
    db.session.add(complaint)
    db.session.flush()  # get the id

    # AI Triage
    result = classify(text)
    complaint.category = result["category"]
    complaint.priority = result["priority"]
    complaint.status   = "Assigned"

    db.session.commit()
    return jsonify({
        "message": "Complaint submitted successfully.",
        "complaint_id": complaint.complaint_id,
        "category": complaint.category,
        "priority": complaint.priority,
    }), 201


@complaints_bp.route("/complaint/<complaint_id>", methods=["GET"])
def track_complaint(complaint_id):
    c = Complaint.query.filter_by(complaint_id=complaint_id.upper()).first()
    if not c:
        return jsonify({"error": "Complaint not found."}), 404
    return jsonify(c.to_dict())
