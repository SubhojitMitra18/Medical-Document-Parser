"""
db.py
Database handling using SQLAlchemy — configured for local MySQL.
No .env file needed.
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# ------------------------------------------------------
# 🔧 MySQL connection settings — modify for your system
# ------------------------------------------------------
MYSQL_USER = "root"          # your MySQL username
MYSQL_PASSWORD = "root"  # your MySQL password
MYSQL_HOST = "localhost"     # usually 'localhost' for local setups
MYSQL_PORT = 3306            # default MySQL port
MYSQL_DB = "medical_reports" # your database name

# Construct SQLAlchemy connection string
DATABASE_URL = (
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
)

# ------------------------------------------------------
# ⚙️ SQLAlchemy Setup
# ------------------------------------------------------
Base = declarative_base()

class Report(Base):
    __tablename__ = 'reports'
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(128))
    patient_name = Column(String(256))
    age = Column(String(32))
    sex = Column(String(32))
    referring_doctor = Column(String(256))
    report_date = Column(String(64))
    exam_date = Column(String(64))
    examination = Column(Text)
    history = Column(Text)
    technique = Column(Text)
    findings = Column(Text)
    impression = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

# Create engine and session
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)

# ------------------------------------------------------
# 🧱 Database Utility Functions
# ------------------------------------------------------
def init_db():
    """Create the reports table if it doesn’t exist."""
    Base.metadata.create_all(bind=engine)

def save_report_to_db(report_dict: dict):
    """Save a single report dictionary to the MySQL database."""
    session = SessionLocal()
    try:
        report = Report(
            patient_id=report_dict.get("Patient ID"),
            patient_name=report_dict.get("Patient Name"),
            age=report_dict.get("Age"),
            sex=report_dict.get("Sex"),
            referring_doctor=report_dict.get("Referring Doctor"),
            report_date=report_dict.get("Report Date"),
            exam_date=report_dict.get("Exam Date"),
            examination=report_dict.get("EXAMINATION"),
            history=report_dict.get("HISTORY"),
            technique=report_dict.get("TECHNIQUE"),
            findings=report_dict.get("FINDINGS"),
            impression=report_dict.get("IMPRESSION"),
        )
        session.add(report)
        session.commit()
        session.refresh(report)
        return report
    except Exception as e:
        session.rollback()
        print(f"[❌] Error saving report: {e}")
        raise e
    finally:
        session.close()
