from backend.database import db
from datetime import datetime
import uuid

class Complaint(db.Model):
    __tablename__ = "complaints"

    id              = db.Column(db.Integer, primary_key=True)
    complaint_id    = db.Column(db.String(20), unique=True,
                                default=lambda: f"CRN{uuid.uuid4().hex[:8].upper()}")
    text            = db.Column(db.Text, nullable=False)
    train_number    = db.Column(db.String(20))
    coach_number    = db.Column(db.String(10))
    pnr             = db.Column(db.String(15))
    category        = db.Column(db.String(50))
    priority        = db.Column(db.String(10))   # High | Medium | Low
    status          = db.Column(db.String(20), default="Pending")
    resolution_note = db.Column(db.Text)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    resolved_at     = db.Column(db.DateTime)

    def to_dict(self):
        return {
            "id": self.id,
            "complaint_id": self.complaint_id,
            "text": self.text,
            "train_number": self.train_number,
            "coach_number": self.coach_number,
            "pnr": self.pnr,
            "category": self.category,
            "priority": self.priority,
            "status": self.status,
            "resolution_note": self.resolution_note,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }
