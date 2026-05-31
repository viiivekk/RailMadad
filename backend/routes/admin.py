from flask import Blueprint, request, jsonify
from backend.models.complaint import Complaint
from backend.database import db
from backend.utils.auth_utils import admin_required
from datetime import datetime, timedelta
from sqlalchemy import func

admin_bp = Blueprint("admin", __name__)


def _date_range():
    days = int(request.args.get("days", 14))
    since = datetime.utcnow() - timedelta(days=days)
    return since


@admin_bp.route("/stats", methods=["GET"])
@admin_required
def stats():
    since = _date_range()
    base = Complaint.query.filter(Complaint.created_at >= since)

    total        = base.count()
    pending      = base.filter(Complaint.status.in_(["Pending", "Assigned"])).count()
    in_progress  = base.filter(Complaint.status == "In Progress").count()
    resolved     = base.filter(Complaint.status == "Resolved").count()

    # Avg resolution time (hours)
    resolved_qs = base.filter(
        Complaint.status == "Resolved",
        Complaint.resolved_at != None
    ).all()
    if resolved_qs:
        times = [(c.resolved_at - c.created_at).total_seconds() / 3600
                 for c in resolved_qs]
        avg_resolution = round(sum(times) / len(times), 1)
    else:
        avg_resolution = 0

    # Trend: complaints per day
    trend = {}
    for c in base.all():
        day = c.created_at.strftime("%Y-%m-%d")
        trend[day] = trend.get(day, 0) + 1

    # Category distribution
    cat_dist = {}
    for c in base.all():
        cat_dist[c.category or "Unknown"] = cat_dist.get(c.category or "Unknown", 0) + 1

    # Hotspots: train+coach combos with most complaints
    hotspots_raw = (
        db.session.query(
            Complaint.train_number,
            Complaint.coach_number,
            Complaint.category,
            func.count(Complaint.id).label("frequency")
        )
        .filter(Complaint.created_at >= since,
                Complaint.train_number != None)
        .group_by(Complaint.train_number, Complaint.coach_number, Complaint.category)
        .order_by(func.count(Complaint.id).desc())
        .limit(10)
        .all()
    )
    hotspots = [
        {"train": r.train_number, "coach": r.coach_number,
         "category": r.category, "frequency": r.frequency}
        for r in hotspots_raw
    ]

    # All complaints for table
    all_complaints = [c.to_dict() for c in base.order_by(Complaint.created_at.desc()).limit(50).all()]

    return jsonify({
        "kpis": {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "resolved": resolved,
            "avg_resolution_hours": avg_resolution,
        },
        "trend": trend,
        "category_distribution": cat_dist,
        "hotspots": hotspots,
        "complaints": all_complaints,
    })
