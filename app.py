"""
Rail Madad AI — Flask Backend
Entry point: python app.py
"""

from flask import Flask
from flask_cors import CORS
from backend.database import db
from backend.routes.auth import auth_bp
from backend.routes.complaints import complaints_bp
from backend.routes.staff import staff_bp
from backend.routes.admin import admin_bp
import os

def create_app():
    app = Flask(
        __name__,
        static_folder="frontend",
        static_url_path=""
    )

    # Config
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "rail-madad-secret-key-2025")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///rail_madad.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    db.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp,       url_prefix="/api/auth")
    app.register_blueprint(complaints_bp, url_prefix="/api")
    app.register_blueprint(staff_bp,      url_prefix="/api/staff")
    app.register_blueprint(admin_bp,      url_prefix="/api/admin")

    # Serve frontend pages
    from flask import send_from_directory

    @app.route("/")
    def index():
        return send_from_directory("frontend", "index.html")

    @app.route("/staff")
    def staff_page():
        return send_from_directory("frontend/pages", "staff.html")

    @app.route("/admin")
    def admin_page():
        return send_from_directory("frontend/pages", "admin.html")

    @app.route("/track")
    def track_page():
        return send_from_directory("frontend/pages", "track.html")

    with app.app_context():
        db.create_all()
        _seed_data()

    return app


def _seed_data():
    """Seed default admin, staff accounts and sample complaints."""
    from backend.database import db
    from backend.models.user import User
    from backend.models.complaint import Complaint
    from datetime import datetime, timedelta
    import random

    if User.query.count() > 0:
        return

    import bcrypt

    def hash_pw(pw):
        return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()

    # Admin
    admin = User(name="Railway Admin", email="admin@railmadad.in",
                 password_hash=hash_pw("admin123"), role="admin", department=None)
    db.session.add(admin)

    # Staff
    staff_accounts = [
        ("Ramesh Kumar",  "cleaning@railmadad.in",  "staff123", "Cleaning"),
        ("Sunil Verma",   "electrical@railmadad.in","staff123", "Electrical"),
        ("Priya Singh",   "security@railmadad.in",  "staff123", "Security"),
        ("Mohan Sharma",  "behavior@railmadad.in",  "staff123", "Staff Behavior"),
        ("Anjali Patil",  "amenities@railmadad.in", "staff123", "Amenities"),
    ]
    for name, email, pw, dept in staff_accounts:
        u = User(name=name, email=email, password_hash=hash_pw(pw),
                 role="staff", department=dept)
        db.session.add(u)

    # Sample complaints
    samples = [
        ("The toilet in coach B3 is very dirty.",      "12045", "B3", "6321401",  "Cleaning",      "Medium", "Resolved"),
        ("AC not working, very hot inside.",            "12046", "A1", None,       "Electrical",    "High",   "Resolved"),
        ("Theft attempt in coach C2.",                  "12047", "C2", "5421234",  "Security",      "High",   "In Progress"),
        ("TTE demanded bribe for seat.",                "12048", "B4", "7821345",  "Staff Behavior","High",   "In Progress"),
        ("No water in pantry car.",                     "12049", "D1", None,       "Amenities",     "Medium", "Pending"),
        ("Coach floor extremely dirty.",                "12045", "B4", None,       "Cleaning",      "Low",    "Resolved"),
        ("Fan not working in compartment.",             "12050", "S2", "8921456",  "Electrical",    "Medium", "Resolved"),
        ("Suspicious bag left near door.",              "12045", "B4", None,       "Security",      "High",   "Pending"),
        ("Food quality very poor and cold.",            "12051", "A2", "3421567",  "Amenities",     "Low",    "Pending"),
        ("Staff rude and unhelpful.",                   "12052", "C3", None,       "Staff Behavior","Medium", "Resolved"),
        ("Charging port not working.",                  "12046", "A1", "9871234",  "Electrical",    "Low",    "Pending"),
        ("Washroom blocked and smelly.",                "12045", "B4", None,       "Cleaning",      "High",   "In Progress"),
        ("Seat broken and uncomfortable.",              "12053", "D2", "4521678",  "Amenities",     "Medium", "Pending"),
        ("Fight between passengers.",                   "12047", "C2", None,       "Security",      "High",   "Resolved"),
        ("No bedroll provided in 3AC.",                 "12054", "B1", "7821900",  "Amenities",     "Low",    "Pending"),
    ]

    base_time = datetime.utcnow() - timedelta(days=14)
    statuses_map = {"Pending": "Pending", "In Progress": "In Progress", "Resolved": "Resolved"}

    for i, (text, train, coach, pnr, cat, pri, status) in enumerate(samples):
        days_offset = random.randint(0, 13)
        c = Complaint(
            text=text,
            train_number=train,
            coach_number=coach,
            pnr=pnr,
            category=cat,
            priority=pri,
            status=status,
            created_at=base_time + timedelta(days=days_offset, hours=random.randint(0,23)),
            resolved_at=(base_time + timedelta(days=days_offset+1)) if status == "Resolved" else None,
            resolution_note="Issue resolved by on-ground staff." if status == "Resolved" else None,
        )
        db.session.add(c)

    db.session.commit()
    print("✅ Database seeded with demo data.")


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
