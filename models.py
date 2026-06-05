from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AccessSubsidyPrograms(Base):
    __tablename__ = "access_subsidy_programs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    program_name = Column(String)
    partner_org = Column(String, nullable=True)
    country = Column(String, nullable=True)
    discount_percentage = Column(Float)
    eligibility_criteria = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BiometricReadings(Base):
    __tablename__ = "biometric_readings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    source_device = Column(String, nullable=True)
    reading_type = Column(String)
    value = Column(Float)
    unit = Column(String, nullable=True)
    recorded_at_dt = Column(DateTime, server_default=text_sql("now()"))


class CarePlans(Base):
    __tablename__ = "care_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_user_id = Column(Integer)
    clinician_user_id = Column(Integer)
    plan_summary = Column(String)
    goals = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ClinicianProfiles(Base):
    __tablename__ = "clinician_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    license_number = Column(String)
    license_country = Column(String)
    specialty = Column(String, nullable=True)
    languages_spoken = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    years_experience = Column(Integer, nullable=True)
    accepts_sliding_scale = Column(Integer)
    is_verified = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GeneticDataRecords(Base):
    __tablename__ = "genetic_data_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    provider = Column(String, nullable=True)
    data_reference = Column(String)
    medication_sensitivities = Column(String, nullable=True)
    linked_at_dt = Column(DateTime, server_default=text_sql("now()"))


class HealthAlerts(Base):
    __tablename__ = "health_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    alert_type = Column(String)
    severity = Column(String)
    title = Column(String)
    body = Column(String)
    is_read = Column(Integer)
    is_dismissed = Column(Integer)
    triggered_at_dt = Column(DateTime, server_default=text_sql("now()"))
    read_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class HealthProfiles(Base):
    __tablename__ = "health_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    mental_health_score = Column(Float, nullable=True)
    current_diagnoses = Column(String, nullable=True)
    medications = Column(String, nullable=True)
    wearable_device_id = Column(String, nullable=True)
    genetic_data_linked = Column(Integer)
    last_assessment_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class JournalEntries(Base):
    __tablename__ = "journal_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    content = Column(String)
    mood_score = Column(Float, nullable=True)
    ai_mood_insight = Column(String, nullable=True)
    tags = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MentalHealthAssessments(Base):
    __tablename__ = "mental_health_assessments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    assessment_type = Column(String)
    raw_responses = Column(String)
    total_score = Column(Float)
    severity_level = Column(String)
    care_pathway_recommendation = Column(String, nullable=True)
    completed_at_dt = Column(DateTime, server_default=text_sql("now()"))


class MoodCheckins(Base):
    __tablename__ = "mood_checkins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    mood_score = Column(Float)
    energy_level = Column(Float, nullable=True)
    anxiety_level = Column(Float, nullable=True)
    notes = Column(String, nullable=True)
    triggered_by = Column(String, nullable=True)
    checked_in_at_dt = Column(DateTime, server_default=text_sql("now()"))


class OutbreakAlerts(Base):
    __tablename__ = "outbreak_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    country = Column(String)
    region = Column(String, nullable=True)
    disease_name = Column(String)
    risk_level = Column(String)
    description = Column(String)
    recommended_actions = Column(String, nullable=True)
    source_url = Column(String, nullable=True)
    is_active = Column(Integer)
    reported_at_dt = Column(DateTime, server_default=text_sql("now()"))
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PatientClinicianAssignments(Base):
    __tablename__ = "patient_clinician_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_user_id = Column(Integer)
    clinician_user_id = Column(Integer)
    assigned_at_dt = Column(DateTime, server_default=text_sql("now()"))
    is_active = Column(Integer)
    consent_given = Column(Integer)


class PeerGroupMemberships(Base):
    __tablename__ = "peer_group_memberships"

    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer)
    user_id = Column(Integer)
    joined_at_dt = Column(DateTime, server_default=text_sql("now()"))
    is_active = Column(Integer)


class PeerGroupMessages(Base):
    __tablename__ = "peer_group_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer)
    sender_user_id = Column(Integer)
    message_body = Column(String)
    is_flagged = Column(Integer)
    sent_at_dt = Column(DateTime, server_default=text_sql("now()"))


class PeerSupportGroups(Base):
    __tablename__ = "peer_support_groups"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    topic = Column(String, nullable=True)
    moderator_user_id = Column(Integer)
    is_active = Column(Integer)
    max_members = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Referrals(Base):
    __tablename__ = "referrals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_user_id = Column(Integer)
    referring_clinician_id = Column(Integer)
    referred_clinician_id = Column(Integer)
    reason = Column(String)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SessionMessages(Base):
    __tablename__ = "session_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    sender_user_id = Column(Integer)
    message_body = Column(String)
    sent_at_dt = Column(DateTime, server_default=text_sql("now()"))
    is_read = Column(Integer)


class SessionNotes(Base):
    __tablename__ = "session_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    clinician_user_id = Column(Integer)
    soap_subjective = Column(String, nullable=True)
    soap_objective = Column(String, nullable=True)
    soap_assessment = Column(String, nullable=True)
    soap_plan = Column(String, nullable=True)
    follow_up_task = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Sessions(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_user_id = Column(Integer)
    clinician_user_id = Column(Integer)
    session_type = Column(String)
    status = Column(String)
    scheduled_at_dt = Column(DateTime, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    notes = Column(String, nullable=True)
    recording_url = Column(String, nullable=True)
    recording_consent = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Subscriptions(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    tier = Column(String)
    price_per_month = Column(Float)
    currency = Column(String)
    is_active = Column(Integer)
    started_at_dt = Column(DateTime, server_default=text_sql("now()"))
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    subsidy_program_id = Column(Integer, nullable=True)


class TherapyProgramTasks(Base):
    __tablename__ = "therapy_program_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    therapy_program_id = Column(Integer)
    day_number = Column(Integer)
    task_title = Column(String)
    task_type = Column(String)
    content = Column(String)
    is_completed = Column(Integer)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TherapyPrograms(Base):
    __tablename__ = "therapy_programs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    program_type = Column(String)
    completion_percentage = Column(Float)
    current_day = Column(Integer)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    last_activity_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WearableDevices(Base):
    __tablename__ = "wearable_devices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    device_name = Column(String)
    device_model = Column(String, nullable=True)
    integration_source = Column(String, nullable=True)
    external_device_id = Column(String, nullable=True)
    is_active = Column(Integer)
    connected_at_dt = Column(DateTime, server_default=text_sql("now()"))
    last_sync_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


