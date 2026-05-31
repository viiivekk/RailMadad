from flask import Blueprint, request, jsonify
from backend.models.complaint import Complaint
from backend.database import db
from backend.utils.auth_utils import login_required
from datetime import datetime

staff_bp = Blueprint("staff", __name__)


@staff_bp.route("/tasks", methods=["GET"])
@login_required
def get_tasks():
    dept = request.user.get("department")
    complaints = (
        Complaint.query
        .filter_by(category=dept)
        .filter(Complaint.status != "Resolved")
        .order_by(Complaint.created_at.desc())
        .all()
    )
    return jsonify([c.to_dict() for c in complaints])


@staff_bp.route("/tasks/<int:cid>/acknowledge", methods=["PATCH"])
@login_required
def acknowledge(cid):
    c = Complaint.query.get_or_404(cid)
    if c.status == "Assigned":
        c.status = "In Progress"
        db.session.commit()
    return jsonify(c.to_dict())


@staff_bp.route("/tasks/<int:cid>/resolve", methods=["PATCH"])
@login_required
def resolve(cid):
    data = request.get_json()
    note = (data.get("note") or "").strip()
    if not note:
        return jsonify({"error": "Resolution note required."}), 422
    c = Complaint.query.get_or_404(cid)
    c.status          = "Resolved"
    c.resolution_note = note
    c.resolved_at     = datetime.utcnow()
    db.session.commit()
    return jsonify(c.to_dict())
