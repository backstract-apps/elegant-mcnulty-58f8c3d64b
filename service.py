from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_peer_group_memberships(
    request: Request,
    db: Session,
):

    query = db.query(models.PeerGroupMemberships)

    peer_group_memberships_all = query.all()
    peer_group_memberships_all = (
        [new_data.to_dict() for new_data in peer_group_memberships_all]
        if peer_group_memberships_all
        else peer_group_memberships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"peer_group_memberships_all": peer_group_memberships_all},
    }
    return res


async def get_outbreak_alerts(
    request: Request,
    db: Session,
):

    query = db.query(models.OutbreakAlerts)

    outbreak_alerts_all = query.all()
    outbreak_alerts_all = (
        [new_data.to_dict() for new_data in outbreak_alerts_all]
        if outbreak_alerts_all
        else outbreak_alerts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outbreak_alerts_all": outbreak_alerts_all},
    }
    return res


async def get_outbreak_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OutbreakAlerts)
    query = query.filter(and_(models.OutbreakAlerts.id == id))

    outbreak_alerts_one = query.first()

    outbreak_alerts_one = (
        (
            outbreak_alerts_one.to_dict()
            if hasattr(outbreak_alerts_one, "to_dict")
            else vars(outbreak_alerts_one)
        )
        if outbreak_alerts_one
        else outbreak_alerts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outbreak_alerts_one": outbreak_alerts_one},
    }
    return res


async def post_outbreak_alerts(
    request: Request,
    db: Session,
    raw_data: schemas.PostOutbreakAlerts,
):
    country: str = raw_data.country
    region: str = raw_data.region
    disease_name: str = raw_data.disease_name
    risk_level: str = raw_data.risk_level
    description: str = raw_data.description
    recommended_actions: str = raw_data.recommended_actions
    source_url: str = raw_data.source_url
    is_active: Union[int, float] = raw_data.is_active
    reported_at_dt: str = convert_to_datetime(raw_data.reported_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "region": region,
        "country": country,
        "is_active": is_active,
        "risk_level": risk_level,
        "source_url": source_url,
        "description": description,
        "disease_name": disease_name,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "reported_at_dt": reported_at_dt,
        "recommended_actions": recommended_actions,
    }
    new_outbreak_alerts = models.OutbreakAlerts(**record_to_be_added)
    db.add(new_outbreak_alerts)
    db.commit()
    db.refresh(new_outbreak_alerts)
    outbreak_alerts_inserted_record = new_outbreak_alerts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outbreak_alerts_inserted_record": outbreak_alerts_inserted_record},
    }
    return res


async def get_peer_support_groups(
    request: Request,
    db: Session,
):

    query = db.query(models.PeerSupportGroups)

    peer_support_groups_all = query.all()
    peer_support_groups_all = (
        [new_data.to_dict() for new_data in peer_support_groups_all]
        if peer_support_groups_all
        else peer_support_groups_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"peer_support_groups_all": peer_support_groups_all},
    }
    return res


async def get_clinician_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.ClinicianProfiles)

    clinician_profiles_all = query.all()
    clinician_profiles_all = (
        [new_data.to_dict() for new_data in clinician_profiles_all]
        if clinician_profiles_all
        else clinician_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clinician_profiles_all": clinician_profiles_all},
    }
    return res


async def get_clinician_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ClinicianProfiles)
    query = query.filter(and_(models.ClinicianProfiles.id == id))

    clinician_profiles_one = query.first()

    clinician_profiles_one = (
        (
            clinician_profiles_one.to_dict()
            if hasattr(clinician_profiles_one, "to_dict")
            else vars(clinician_profiles_one)
        )
        if clinician_profiles_one
        else clinician_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clinician_profiles_one": clinician_profiles_one},
    }
    return res


async def post_genetic_data_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostGeneticDataRecords,
):
    user_id: Union[int, float] = raw_data.user_id
    provider: str = raw_data.provider
    data_reference: str = raw_data.data_reference
    medication_sensitivities: str = raw_data.medication_sensitivities
    linked_at_dt: str = convert_to_datetime(raw_data.linked_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "provider": provider,
        "linked_at_dt": linked_at_dt,
        "data_reference": data_reference,
        "medication_sensitivities": medication_sensitivities,
    }
    new_genetic_data_records = models.GeneticDataRecords(**record_to_be_added)
    db.add(new_genetic_data_records)
    db.commit()
    db.refresh(new_genetic_data_records)
    genetic_data_records_inserted_record = new_genetic_data_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "genetic_data_records_inserted_record": genetic_data_records_inserted_record
        },
    }
    return res


async def get_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.Subscriptions)

    subscriptions_all = query.all()
    subscriptions_all = (
        [new_data.to_dict() for new_data in subscriptions_all]
        if subscriptions_all
        else subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_all": subscriptions_all},
    }
    return res


async def post_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessions,
):
    patient_user_id: Union[int, float] = raw_data.patient_user_id
    clinician_user_id: Union[int, float] = raw_data.clinician_user_id
    session_type: str = raw_data.session_type
    status: str = raw_data.status
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    notes: str = raw_data.notes
    recording_url: str = raw_data.recording_url
    recording_consent: Union[int, float] = raw_data.recording_consent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "status": status,
        "ended_at_dt": ended_at_dt,
        "session_type": session_type,
        "created_at_dt": created_at_dt,
        "recording_url": recording_url,
        "patient_user_id": patient_user_id,
        "scheduled_at_dt": scheduled_at_dt,
        "clinician_user_id": clinician_user_id,
        "recording_consent": recording_consent,
    }
    new_sessions = models.Sessions(**record_to_be_added)
    db.add(new_sessions)
    db.commit()
    db.refresh(new_sessions)
    sessions_inserted_record = new_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_inserted_record": sessions_inserted_record},
    }
    return res


async def get_mood_checkins(
    request: Request,
    db: Session,
):

    query = db.query(models.MoodCheckins)

    mood_checkins_all = query.all()
    mood_checkins_all = (
        [new_data.to_dict() for new_data in mood_checkins_all]
        if mood_checkins_all
        else mood_checkins_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mood_checkins_all": mood_checkins_all},
    }
    return res


async def get_mood_checkins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MoodCheckins)
    query = query.filter(and_(models.MoodCheckins.id == id))

    mood_checkins_one = query.first()

    mood_checkins_one = (
        (
            mood_checkins_one.to_dict()
            if hasattr(mood_checkins_one, "to_dict")
            else vars(mood_checkins_one)
        )
        if mood_checkins_one
        else mood_checkins_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mood_checkins_one": mood_checkins_one},
    }
    return res


async def post_mood_checkins(
    request: Request,
    db: Session,
    raw_data: schemas.PostMoodCheckins,
):
    user_id: Union[int, float] = raw_data.user_id
    mood_score: float = raw_data.mood_score
    energy_level: float = raw_data.energy_level
    anxiety_level: float = raw_data.anxiety_level
    notes: str = raw_data.notes
    triggered_by: str = raw_data.triggered_by
    checked_in_at_dt: str = convert_to_datetime(raw_data.checked_in_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "mood_score": mood_score,
        "energy_level": energy_level,
        "triggered_by": triggered_by,
        "anxiety_level": anxiety_level,
        "checked_in_at_dt": checked_in_at_dt,
    }
    new_mood_checkins = models.MoodCheckins(**record_to_be_added)
    db.add(new_mood_checkins)
    db.commit()
    db.refresh(new_mood_checkins)
    mood_checkins_inserted_record = new_mood_checkins.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mood_checkins_inserted_record": mood_checkins_inserted_record},
    }
    return res


async def get_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    sessions_one = query.first()

    sessions_one = (
        (
            sessions_one.to_dict()
            if hasattr(sessions_one, "to_dict")
            else vars(sessions_one)
        )
        if sessions_one
        else sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_one": sessions_one},
    }
    return res


async def get_biometric_readings(
    request: Request,
    db: Session,
):

    query = db.query(models.BiometricReadings)

    biometric_readings_all = query.all()
    biometric_readings_all = (
        [new_data.to_dict() for new_data in biometric_readings_all]
        if biometric_readings_all
        else biometric_readings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"biometric_readings_all": biometric_readings_all},
    }
    return res


async def post_peer_group_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostPeerGroupMessages,
):
    group_id: Union[int, float] = raw_data.group_id
    sender_user_id: Union[int, float] = raw_data.sender_user_id
    message_body: str = raw_data.message_body
    is_flagged: Union[int, float] = raw_data.is_flagged
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "group_id": group_id,
        "is_flagged": is_flagged,
        "sent_at_dt": sent_at_dt,
        "message_body": message_body,
        "sender_user_id": sender_user_id,
    }
    new_peer_group_messages = models.PeerGroupMessages(**record_to_be_added)
    db.add(new_peer_group_messages)
    db.commit()
    db.refresh(new_peer_group_messages)
    peer_group_messages_inserted_record = new_peer_group_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "peer_group_messages_inserted_record": peer_group_messages_inserted_record
        },
    }
    return res


async def get_care_plans(
    request: Request,
    db: Session,
):

    query = db.query(models.CarePlans)

    care_plans_all = query.all()
    care_plans_all = (
        [new_data.to_dict() for new_data in care_plans_all]
        if care_plans_all
        else care_plans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_plans_all": care_plans_all},
    }
    return res


async def get_care_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CarePlans)
    query = query.filter(and_(models.CarePlans.id == id))

    care_plans_one = query.first()

    care_plans_one = (
        (
            care_plans_one.to_dict()
            if hasattr(care_plans_one, "to_dict")
            else vars(care_plans_one)
        )
        if care_plans_one
        else care_plans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_plans_one": care_plans_one},
    }
    return res


async def get_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.Sessions)

    sessions_all = query.all()
    sessions_all = (
        [new_data.to_dict() for new_data in sessions_all]
        if sessions_all
        else sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_all": sessions_all},
    }
    return res


async def get_session_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionMessages)

    session_messages_all = query.all()
    session_messages_all = (
        [new_data.to_dict() for new_data in session_messages_all]
        if session_messages_all
        else session_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_messages_all": session_messages_all},
    }
    return res


async def get_session_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionMessages)
    query = query.filter(and_(models.SessionMessages.id == id))

    session_messages_one = query.first()

    session_messages_one = (
        (
            session_messages_one.to_dict()
            if hasattr(session_messages_one, "to_dict")
            else vars(session_messages_one)
        )
        if session_messages_one
        else session_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_messages_one": session_messages_one},
    }
    return res


async def get_patient_clinician_assignments(
    request: Request,
    db: Session,
):

    query = db.query(models.PatientClinicianAssignments)

    patient_clinician_assignments_all = query.all()
    patient_clinician_assignments_all = (
        [new_data.to_dict() for new_data in patient_clinician_assignments_all]
        if patient_clinician_assignments_all
        else patient_clinician_assignments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "patient_clinician_assignments_all": patient_clinician_assignments_all
        },
    }
    return res


async def get_patient_clinician_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PatientClinicianAssignments)
    query = query.filter(and_(models.PatientClinicianAssignments.id == id))

    patient_clinician_assignments_one = query.first()

    patient_clinician_assignments_one = (
        (
            patient_clinician_assignments_one.to_dict()
            if hasattr(patient_clinician_assignments_one, "to_dict")
            else vars(patient_clinician_assignments_one)
        )
        if patient_clinician_assignments_one
        else patient_clinician_assignments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "patient_clinician_assignments_one": patient_clinician_assignments_one
        },
    }
    return res


async def post_patient_clinician_assignments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPatientClinicianAssignments,
):
    patient_user_id: Union[int, float] = raw_data.patient_user_id
    clinician_user_id: Union[int, float] = raw_data.clinician_user_id
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    consent_given: Union[int, float] = raw_data.consent_given

    record_to_be_added = {
        "is_active": is_active,
        "consent_given": consent_given,
        "assigned_at_dt": assigned_at_dt,
        "patient_user_id": patient_user_id,
        "clinician_user_id": clinician_user_id,
    }
    new_patient_clinician_assignments = models.PatientClinicianAssignments(
        **record_to_be_added
    )
    db.add(new_patient_clinician_assignments)
    db.commit()
    db.refresh(new_patient_clinician_assignments)
    patient_clinician_assignments_inserted_record = (
        new_patient_clinician_assignments.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "patient_clinician_assignments_inserted_record": patient_clinician_assignments_inserted_record
        },
    }
    return res


async def get_health_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.HealthProfiles)

    health_profiles_all = query.all()
    health_profiles_all = (
        [new_data.to_dict() for new_data in health_profiles_all]
        if health_profiles_all
        else health_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_profiles_all": health_profiles_all},
    }
    return res


async def get_genetic_data_records(
    request: Request,
    db: Session,
):

    query = db.query(models.GeneticDataRecords)

    genetic_data_records_all = query.all()
    genetic_data_records_all = (
        [new_data.to_dict() for new_data in genetic_data_records_all]
        if genetic_data_records_all
        else genetic_data_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"genetic_data_records_all": genetic_data_records_all},
    }
    return res


async def get_genetic_data_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GeneticDataRecords)
    query = query.filter(and_(models.GeneticDataRecords.id == id))

    genetic_data_records_one = query.first()

    genetic_data_records_one = (
        (
            genetic_data_records_one.to_dict()
            if hasattr(genetic_data_records_one, "to_dict")
            else vars(genetic_data_records_one)
        )
        if genetic_data_records_one
        else genetic_data_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"genetic_data_records_one": genetic_data_records_one},
    }
    return res


async def get_mental_health_assessments(
    request: Request,
    db: Session,
):

    query = db.query(models.MentalHealthAssessments)

    mental_health_assessments_all = query.all()
    mental_health_assessments_all = (
        [new_data.to_dict() for new_data in mental_health_assessments_all]
        if mental_health_assessments_all
        else mental_health_assessments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mental_health_assessments_all": mental_health_assessments_all},
    }
    return res


async def get_mental_health_assessments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MentalHealthAssessments)
    query = query.filter(and_(models.MentalHealthAssessments.id == id))

    mental_health_assessments_one = query.first()

    mental_health_assessments_one = (
        (
            mental_health_assessments_one.to_dict()
            if hasattr(mental_health_assessments_one, "to_dict")
            else vars(mental_health_assessments_one)
        )
        if mental_health_assessments_one
        else mental_health_assessments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mental_health_assessments_one": mental_health_assessments_one},
    }
    return res


async def get_session_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionNotes)

    session_notes_all = query.all()
    session_notes_all = (
        [new_data.to_dict() for new_data in session_notes_all]
        if session_notes_all
        else session_notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_notes_all": session_notes_all},
    }
    return res


async def get_access_subsidy_programs(
    request: Request,
    db: Session,
):

    query = db.query(models.AccessSubsidyPrograms)

    access_subsidy_programs_all = query.all()
    access_subsidy_programs_all = (
        [new_data.to_dict() for new_data in access_subsidy_programs_all]
        if access_subsidy_programs_all
        else access_subsidy_programs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"access_subsidy_programs_all": access_subsidy_programs_all},
    }
    return res


async def get_access_subsidy_programs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AccessSubsidyPrograms)
    query = query.filter(and_(models.AccessSubsidyPrograms.id == id))

    access_subsidy_programs_one = query.first()

    access_subsidy_programs_one = (
        (
            access_subsidy_programs_one.to_dict()
            if hasattr(access_subsidy_programs_one, "to_dict")
            else vars(access_subsidy_programs_one)
        )
        if access_subsidy_programs_one
        else access_subsidy_programs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"access_subsidy_programs_one": access_subsidy_programs_one},
    }
    return res


async def post_access_subsidy_programs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAccessSubsidyPrograms,
):
    program_name: str = raw_data.program_name
    partner_org: str = raw_data.partner_org
    country: str = raw_data.country
    discount_percentage: float = raw_data.discount_percentage
    eligibility_criteria: str = raw_data.eligibility_criteria
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "country": country,
        "is_active": is_active,
        "partner_org": partner_org,
        "program_name": program_name,
        "created_at_dt": created_at_dt,
        "discount_percentage": discount_percentage,
        "eligibility_criteria": eligibility_criteria,
    }
    new_access_subsidy_programs = models.AccessSubsidyPrograms(**record_to_be_added)
    db.add(new_access_subsidy_programs)
    db.commit()
    db.refresh(new_access_subsidy_programs)
    access_subsidy_programs_inserted_record = new_access_subsidy_programs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "access_subsidy_programs_inserted_record": access_subsidy_programs_inserted_record
        },
    }
    return res


async def put_access_subsidy_programs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAccessSubsidyProgramsId,
):
    id: str = raw_data.id
    program_name: str = raw_data.program_name
    partner_org: str = raw_data.partner_org
    country: str = raw_data.country
    discount_percentage: float = raw_data.discount_percentage
    eligibility_criteria: str = raw_data.eligibility_criteria
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AccessSubsidyPrograms)
    query = query.filter(and_(models.AccessSubsidyPrograms.id == id))
    access_subsidy_programs_edited_record = query.first()

    if access_subsidy_programs_edited_record:
        for key, value in {
            "id": id,
            "country": country,
            "is_active": is_active,
            "partner_org": partner_org,
            "program_name": program_name,
            "created_at_dt": created_at_dt,
            "discount_percentage": discount_percentage,
            "eligibility_criteria": eligibility_criteria,
        }.items():
            setattr(access_subsidy_programs_edited_record, key, value)

        db.commit()

        db.refresh(access_subsidy_programs_edited_record)

        access_subsidy_programs_edited_record = (
            access_subsidy_programs_edited_record.to_dict()
            if hasattr(access_subsidy_programs_edited_record, "to_dict")
            else vars(access_subsidy_programs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "access_subsidy_programs_edited_record": access_subsidy_programs_edited_record
        },
    }
    return res


async def post_session_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionMessages,
):
    session_id: Union[int, float] = raw_data.session_id
    sender_user_id: Union[int, float] = raw_data.sender_user_id
    message_body: str = raw_data.message_body
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    is_read: Union[int, float] = raw_data.is_read

    record_to_be_added = {
        "is_read": is_read,
        "sent_at_dt": sent_at_dt,
        "session_id": session_id,
        "message_body": message_body,
        "sender_user_id": sender_user_id,
    }
    new_session_messages = models.SessionMessages(**record_to_be_added)
    db.add(new_session_messages)
    db.commit()
    db.refresh(new_session_messages)
    session_messages_inserted_record = new_session_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_messages_inserted_record": session_messages_inserted_record},
    }
    return res


async def post_mental_health_assessments(
    request: Request,
    db: Session,
    raw_data: schemas.PostMentalHealthAssessments,
):
    user_id: Union[int, float] = raw_data.user_id
    assessment_type: str = raw_data.assessment_type
    raw_responses: str = raw_data.raw_responses
    total_score: float = raw_data.total_score
    severity_level: str = raw_data.severity_level
    care_pathway_recommendation: str = raw_data.care_pathway_recommendation
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "total_score": total_score,
        "raw_responses": raw_responses,
        "severity_level": severity_level,
        "assessment_type": assessment_type,
        "completed_at_dt": completed_at_dt,
        "care_pathway_recommendation": care_pathway_recommendation,
    }
    new_mental_health_assessments = models.MentalHealthAssessments(**record_to_be_added)
    db.add(new_mental_health_assessments)
    db.commit()
    db.refresh(new_mental_health_assessments)
    mental_health_assessments_inserted_record = new_mental_health_assessments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mental_health_assessments_inserted_record": mental_health_assessments_inserted_record
        },
    }
    return res


async def put_mental_health_assessments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMentalHealthAssessmentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    assessment_type: str = raw_data.assessment_type
    raw_responses: str = raw_data.raw_responses
    total_score: float = raw_data.total_score
    severity_level: str = raw_data.severity_level
    care_pathway_recommendation: str = raw_data.care_pathway_recommendation
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.MentalHealthAssessments)
    query = query.filter(and_(models.MentalHealthAssessments.id == id))
    mental_health_assessments_edited_record = query.first()

    if mental_health_assessments_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "total_score": total_score,
            "raw_responses": raw_responses,
            "severity_level": severity_level,
            "assessment_type": assessment_type,
            "completed_at_dt": completed_at_dt,
            "care_pathway_recommendation": care_pathway_recommendation,
        }.items():
            setattr(mental_health_assessments_edited_record, key, value)

        db.commit()

        db.refresh(mental_health_assessments_edited_record)

        mental_health_assessments_edited_record = (
            mental_health_assessments_edited_record.to_dict()
            if hasattr(mental_health_assessments_edited_record, "to_dict")
            else vars(mental_health_assessments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mental_health_assessments_edited_record": mental_health_assessments_edited_record
        },
    }
    return res


async def delete_mental_health_assessments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MentalHealthAssessments)
    query = query.filter(and_(models.MentalHealthAssessments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mental_health_assessments_deleted = record_to_delete.to_dict()
    else:
        mental_health_assessments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mental_health_assessments_deleted": mental_health_assessments_deleted
        },
    }
    return res


async def get_wearable_devices(
    request: Request,
    db: Session,
):

    query = db.query(models.WearableDevices)

    wearable_devices_all = query.all()
    wearable_devices_all = (
        [new_data.to_dict() for new_data in wearable_devices_all]
        if wearable_devices_all
        else wearable_devices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wearable_devices_all": wearable_devices_all},
    }
    return res


async def post_therapy_programs(
    request: Request,
    db: Session,
    raw_data: schemas.PostTherapyPrograms,
):
    user_id: Union[int, float] = raw_data.user_id
    program_type: str = raw_data.program_type
    completion_percentage: float = raw_data.completion_percentage
    current_day: Union[int, float] = raw_data.current_day
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    last_activity_at_dt: str = convert_to_datetime(raw_data.last_activity_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "current_day": current_day,
        "program_type": program_type,
        "started_at_dt": started_at_dt,
        "last_activity_at_dt": last_activity_at_dt,
        "completion_percentage": completion_percentage,
    }
    new_therapy_programs = models.TherapyPrograms(**record_to_be_added)
    db.add(new_therapy_programs)
    db.commit()
    db.refresh(new_therapy_programs)
    therapy_programs_inserted_record = new_therapy_programs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"therapy_programs_inserted_record": therapy_programs_inserted_record},
    }
    return res


async def put_mood_checkins_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMoodCheckinsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    mood_score: float = raw_data.mood_score
    energy_level: float = raw_data.energy_level
    anxiety_level: float = raw_data.anxiety_level
    notes: str = raw_data.notes
    triggered_by: str = raw_data.triggered_by
    checked_in_at_dt: str = convert_to_datetime(raw_data.checked_in_at_dt)

    query = db.query(models.MoodCheckins)
    query = query.filter(and_(models.MoodCheckins.id == id))
    mood_checkins_edited_record = query.first()

    if mood_checkins_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "mood_score": mood_score,
            "energy_level": energy_level,
            "triggered_by": triggered_by,
            "anxiety_level": anxiety_level,
            "checked_in_at_dt": checked_in_at_dt,
        }.items():
            setattr(mood_checkins_edited_record, key, value)

        db.commit()

        db.refresh(mood_checkins_edited_record)

        mood_checkins_edited_record = (
            mood_checkins_edited_record.to_dict()
            if hasattr(mood_checkins_edited_record, "to_dict")
            else vars(mood_checkins_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mood_checkins_edited_record": mood_checkins_edited_record},
    }
    return res


async def delete_mood_checkins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MoodCheckins)
    query = query.filter(and_(models.MoodCheckins.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mood_checkins_deleted = record_to_delete.to_dict()
    else:
        mood_checkins_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mood_checkins_deleted": mood_checkins_deleted},
    }
    return res


async def delete_access_subsidy_programs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AccessSubsidyPrograms)
    query = query.filter(and_(models.AccessSubsidyPrograms.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        access_subsidy_programs_deleted = record_to_delete.to_dict()
    else:
        access_subsidy_programs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"access_subsidy_programs_deleted": access_subsidy_programs_deleted},
    }
    return res


async def get_therapy_program_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.TherapyProgramTasks)

    therapy_program_tasks_all = query.all()
    therapy_program_tasks_all = (
        [new_data.to_dict() for new_data in therapy_program_tasks_all]
        if therapy_program_tasks_all
        else therapy_program_tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"therapy_program_tasks_all": therapy_program_tasks_all},
    }
    return res


async def get_therapy_program_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TherapyProgramTasks)
    query = query.filter(and_(models.TherapyProgramTasks.id == id))

    therapy_program_tasks_one = query.first()

    therapy_program_tasks_one = (
        (
            therapy_program_tasks_one.to_dict()
            if hasattr(therapy_program_tasks_one, "to_dict")
            else vars(therapy_program_tasks_one)
        )
        if therapy_program_tasks_one
        else therapy_program_tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"therapy_program_tasks_one": therapy_program_tasks_one},
    }
    return res


async def post_therapy_program_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTherapyProgramTasks,
):
    therapy_program_id: Union[int, float] = raw_data.therapy_program_id
    day_number: Union[int, float] = raw_data.day_number
    task_title: str = raw_data.task_title
    task_type: str = raw_data.task_type
    content: str = raw_data.content
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "content": content,
        "task_type": task_type,
        "day_number": day_number,
        "task_title": task_title,
        "is_completed": is_completed,
        "completed_at_dt": completed_at_dt,
        "therapy_program_id": therapy_program_id,
    }
    new_therapy_program_tasks = models.TherapyProgramTasks(**record_to_be_added)
    db.add(new_therapy_program_tasks)
    db.commit()
    db.refresh(new_therapy_program_tasks)
    therapy_program_tasks_inserted_record = new_therapy_program_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "therapy_program_tasks_inserted_record": therapy_program_tasks_inserted_record
        },
    }
    return res


async def put_outbreak_alerts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOutbreakAlertsId,
):
    id: str = raw_data.id
    country: str = raw_data.country
    region: str = raw_data.region
    disease_name: str = raw_data.disease_name
    risk_level: str = raw_data.risk_level
    description: str = raw_data.description
    recommended_actions: str = raw_data.recommended_actions
    source_url: str = raw_data.source_url
    is_active: Union[int, float] = raw_data.is_active
    reported_at_dt: str = convert_to_datetime(raw_data.reported_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OutbreakAlerts)
    query = query.filter(and_(models.OutbreakAlerts.id == id))
    outbreak_alerts_edited_record = query.first()

    if outbreak_alerts_edited_record:
        for key, value in {
            "id": id,
            "region": region,
            "country": country,
            "is_active": is_active,
            "risk_level": risk_level,
            "source_url": source_url,
            "description": description,
            "disease_name": disease_name,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "reported_at_dt": reported_at_dt,
            "recommended_actions": recommended_actions,
        }.items():
            setattr(outbreak_alerts_edited_record, key, value)

        db.commit()

        db.refresh(outbreak_alerts_edited_record)

        outbreak_alerts_edited_record = (
            outbreak_alerts_edited_record.to_dict()
            if hasattr(outbreak_alerts_edited_record, "to_dict")
            else vars(outbreak_alerts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outbreak_alerts_edited_record": outbreak_alerts_edited_record},
    }
    return res


async def delete_outbreak_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OutbreakAlerts)
    query = query.filter(and_(models.OutbreakAlerts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        outbreak_alerts_deleted = record_to_delete.to_dict()
    else:
        outbreak_alerts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"outbreak_alerts_deleted": outbreak_alerts_deleted},
    }
    return res


async def get_peer_support_groups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PeerSupportGroups)
    query = query.filter(and_(models.PeerSupportGroups.id == id))

    peer_support_groups_one = query.first()

    peer_support_groups_one = (
        (
            peer_support_groups_one.to_dict()
            if hasattr(peer_support_groups_one, "to_dict")
            else vars(peer_support_groups_one)
        )
        if peer_support_groups_one
        else peer_support_groups_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"peer_support_groups_one": peer_support_groups_one},
    }
    return res


async def post_peer_support_groups(
    request: Request,
    db: Session,
    raw_data: schemas.PostPeerSupportGroups,
):
    name: str = raw_data.name
    description: str = raw_data.description
    topic: str = raw_data.topic
    moderator_user_id: Union[int, float] = raw_data.moderator_user_id
    is_active: Union[int, float] = raw_data.is_active
    max_members: Union[int, float] = raw_data.max_members
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "topic": topic,
        "is_active": is_active,
        "description": description,
        "max_members": max_members,
        "created_at_dt": created_at_dt,
        "moderator_user_id": moderator_user_id,
    }
    new_peer_support_groups = models.PeerSupportGroups(**record_to_be_added)
    db.add(new_peer_support_groups)
    db.commit()
    db.refresh(new_peer_support_groups)
    peer_support_groups_inserted_record = new_peer_support_groups.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "peer_support_groups_inserted_record": peer_support_groups_inserted_record
        },
    }
    return res


async def put_peer_support_groups_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPeerSupportGroupsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    topic: str = raw_data.topic
    moderator_user_id: Union[int, float] = raw_data.moderator_user_id
    is_active: Union[int, float] = raw_data.is_active
    max_members: Union[int, float] = raw_data.max_members
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PeerSupportGroups)
    query = query.filter(and_(models.PeerSupportGroups.id == id))
    peer_support_groups_edited_record = query.first()

    if peer_support_groups_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "topic": topic,
            "is_active": is_active,
            "description": description,
            "max_members": max_members,
            "created_at_dt": created_at_dt,
            "moderator_user_id": moderator_user_id,
        }.items():
            setattr(peer_support_groups_edited_record, key, value)

        db.commit()

        db.refresh(peer_support_groups_edited_record)

        peer_support_groups_edited_record = (
            peer_support_groups_edited_record.to_dict()
            if hasattr(peer_support_groups_edited_record, "to_dict")
            else vars(peer_support_groups_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "peer_support_groups_edited_record": peer_support_groups_edited_record
        },
    }
    return res


async def delete_peer_support_groups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PeerSupportGroups)
    query = query.filter(and_(models.PeerSupportGroups.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        peer_support_groups_deleted = record_to_delete.to_dict()
    else:
        peer_support_groups_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"peer_support_groups_deleted": peer_support_groups_deleted},
    }
    return res


async def get_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    subscriptions_one = query.first()

    subscriptions_one = (
        (
            subscriptions_one.to_dict()
            if hasattr(subscriptions_one, "to_dict")
            else vars(subscriptions_one)
        )
        if subscriptions_one
        else subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_one": subscriptions_one},
    }
    return res


async def post_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptions,
):
    user_id: Union[int, float] = raw_data.user_id
    tier: str = raw_data.tier
    price_per_month: float = raw_data.price_per_month
    currency: str = raw_data.currency
    is_active: Union[int, float] = raw_data.is_active
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    subsidy_program_id: Union[int, float] = raw_data.subsidy_program_id

    record_to_be_added = {
        "tier": tier,
        "user_id": user_id,
        "currency": currency,
        "is_active": is_active,
        "expires_at_dt": expires_at_dt,
        "started_at_dt": started_at_dt,
        "price_per_month": price_per_month,
        "subsidy_program_id": subsidy_program_id,
    }
    new_subscriptions = models.Subscriptions(**record_to_be_added)
    db.add(new_subscriptions)
    db.commit()
    db.refresh(new_subscriptions)
    subscriptions_inserted_record = new_subscriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_inserted_record": subscriptions_inserted_record},
    }
    return res


async def put_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    tier: str = raw_data.tier
    price_per_month: float = raw_data.price_per_month
    currency: str = raw_data.currency
    is_active: Union[int, float] = raw_data.is_active
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    subsidy_program_id: Union[int, float] = raw_data.subsidy_program_id

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))
    subscriptions_edited_record = query.first()

    if subscriptions_edited_record:
        for key, value in {
            "id": id,
            "tier": tier,
            "user_id": user_id,
            "currency": currency,
            "is_active": is_active,
            "expires_at_dt": expires_at_dt,
            "started_at_dt": started_at_dt,
            "price_per_month": price_per_month,
            "subsidy_program_id": subsidy_program_id,
        }.items():
            setattr(subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(subscriptions_edited_record)

        subscriptions_edited_record = (
            subscriptions_edited_record.to_dict()
            if hasattr(subscriptions_edited_record, "to_dict")
            else vars(subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_edited_record": subscriptions_edited_record},
    }
    return res


async def delete_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscriptions_deleted = record_to_delete.to_dict()
    else:
        subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_deleted": subscriptions_deleted},
    }
    return res


async def get_peer_group_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PeerGroupMemberships)
    query = query.filter(and_(models.PeerGroupMemberships.id == id))

    peer_group_memberships_one = query.first()

    peer_group_memberships_one = (
        (
            peer_group_memberships_one.to_dict()
            if hasattr(peer_group_memberships_one, "to_dict")
            else vars(peer_group_memberships_one)
        )
        if peer_group_memberships_one
        else peer_group_memberships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"peer_group_memberships_one": peer_group_memberships_one},
    }
    return res


async def post_peer_group_memberships(
    request: Request,
    db: Session,
    raw_data: schemas.PostPeerGroupMemberships,
):
    group_id: Union[int, float] = raw_data.group_id
    user_id: Union[int, float] = raw_data.user_id
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    is_active: Union[int, float] = raw_data.is_active

    record_to_be_added = {
        "user_id": user_id,
        "group_id": group_id,
        "is_active": is_active,
        "joined_at_dt": joined_at_dt,
    }
    new_peer_group_memberships = models.PeerGroupMemberships(**record_to_be_added)
    db.add(new_peer_group_memberships)
    db.commit()
    db.refresh(new_peer_group_memberships)
    peer_group_memberships_inserted_record = new_peer_group_memberships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "peer_group_memberships_inserted_record": peer_group_memberships_inserted_record
        },
    }
    return res


async def put_peer_group_memberships_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPeerGroupMembershipsId,
):
    id: str = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    user_id: Union[int, float] = raw_data.user_id
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    is_active: Union[int, float] = raw_data.is_active

    query = db.query(models.PeerGroupMemberships)
    query = query.filter(and_(models.PeerGroupMemberships.id == id))
    peer_group_memberships_edited_record = query.first()

    if peer_group_memberships_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "group_id": group_id,
            "is_active": is_active,
            "joined_at_dt": joined_at_dt,
        }.items():
            setattr(peer_group_memberships_edited_record, key, value)

        db.commit()

        db.refresh(peer_group_memberships_edited_record)

        peer_group_memberships_edited_record = (
            peer_group_memberships_edited_record.to_dict()
            if hasattr(peer_group_memberships_edited_record, "to_dict")
            else vars(peer_group_memberships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "peer_group_memberships_edited_record": peer_group_memberships_edited_record
        },
    }
    return res


async def delete_peer_group_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PeerGroupMemberships)
    query = query.filter(and_(models.PeerGroupMemberships.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        peer_group_memberships_deleted = record_to_delete.to_dict()
    else:
        peer_group_memberships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"peer_group_memberships_deleted": peer_group_memberships_deleted},
    }
    return res


async def get_session_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionNotes)
    query = query.filter(and_(models.SessionNotes.id == id))

    session_notes_one = query.first()

    session_notes_one = (
        (
            session_notes_one.to_dict()
            if hasattr(session_notes_one, "to_dict")
            else vars(session_notes_one)
        )
        if session_notes_one
        else session_notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_notes_one": session_notes_one},
    }
    return res


async def post_session_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionNotes,
):
    session_id: Union[int, float] = raw_data.session_id
    clinician_user_id: Union[int, float] = raw_data.clinician_user_id
    soap_subjective: str = raw_data.soap_subjective
    soap_objective: str = raw_data.soap_objective
    soap_assessment: str = raw_data.soap_assessment
    soap_plan: str = raw_data.soap_plan
    follow_up_task: str = raw_data.follow_up_task
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "soap_plan": soap_plan,
        "session_id": session_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "follow_up_task": follow_up_task,
        "soap_objective": soap_objective,
        "soap_assessment": soap_assessment,
        "soap_subjective": soap_subjective,
        "clinician_user_id": clinician_user_id,
    }
    new_session_notes = models.SessionNotes(**record_to_be_added)
    db.add(new_session_notes)
    db.commit()
    db.refresh(new_session_notes)
    session_notes_inserted_record = new_session_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_notes_inserted_record": session_notes_inserted_record},
    }
    return res


async def put_session_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionNotesId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    clinician_user_id: Union[int, float] = raw_data.clinician_user_id
    soap_subjective: str = raw_data.soap_subjective
    soap_objective: str = raw_data.soap_objective
    soap_assessment: str = raw_data.soap_assessment
    soap_plan: str = raw_data.soap_plan
    follow_up_task: str = raw_data.follow_up_task
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SessionNotes)
    query = query.filter(and_(models.SessionNotes.id == id))
    session_notes_edited_record = query.first()

    if session_notes_edited_record:
        for key, value in {
            "id": id,
            "soap_plan": soap_plan,
            "session_id": session_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "follow_up_task": follow_up_task,
            "soap_objective": soap_objective,
            "soap_assessment": soap_assessment,
            "soap_subjective": soap_subjective,
            "clinician_user_id": clinician_user_id,
        }.items():
            setattr(session_notes_edited_record, key, value)

        db.commit()

        db.refresh(session_notes_edited_record)

        session_notes_edited_record = (
            session_notes_edited_record.to_dict()
            if hasattr(session_notes_edited_record, "to_dict")
            else vars(session_notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_notes_edited_record": session_notes_edited_record},
    }
    return res


async def delete_session_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionNotes)
    query = query.filter(and_(models.SessionNotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_notes_deleted = record_to_delete.to_dict()
    else:
        session_notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_notes_deleted": session_notes_deleted},
    }
    return res


async def put_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionsId,
):
    id: str = raw_data.id
    patient_user_id: Union[int, float] = raw_data.patient_user_id
    clinician_user_id: Union[int, float] = raw_data.clinician_user_id
    session_type: str = raw_data.session_type
    status: str = raw_data.status
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    notes: str = raw_data.notes
    recording_url: str = raw_data.recording_url
    recording_consent: Union[int, float] = raw_data.recording_consent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))
    sessions_edited_record = query.first()

    if sessions_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "status": status,
            "ended_at_dt": ended_at_dt,
            "session_type": session_type,
            "created_at_dt": created_at_dt,
            "recording_url": recording_url,
            "patient_user_id": patient_user_id,
            "scheduled_at_dt": scheduled_at_dt,
            "clinician_user_id": clinician_user_id,
            "recording_consent": recording_consent,
        }.items():
            setattr(sessions_edited_record, key, value)

        db.commit()

        db.refresh(sessions_edited_record)

        sessions_edited_record = (
            sessions_edited_record.to_dict()
            if hasattr(sessions_edited_record, "to_dict")
            else vars(sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_edited_record": sessions_edited_record},
    }
    return res


async def delete_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sessions_deleted = record_to_delete.to_dict()
    else:
        sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_deleted": sessions_deleted},
    }
    return res


async def post_clinician_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostClinicianProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    license_number: str = raw_data.license_number
    license_country: str = raw_data.license_country
    specialty: str = raw_data.specialty
    languages_spoken: str = raw_data.languages_spoken
    bio: str = raw_data.bio
    years_experience: Union[int, float] = raw_data.years_experience
    accepts_sliding_scale: Union[int, float] = raw_data.accepts_sliding_scale
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "specialty": specialty,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
        "license_number": license_number,
        "license_country": license_country,
        "languages_spoken": languages_spoken,
        "years_experience": years_experience,
        "accepts_sliding_scale": accepts_sliding_scale,
    }
    new_clinician_profiles = models.ClinicianProfiles(**record_to_be_added)
    db.add(new_clinician_profiles)
    db.commit()
    db.refresh(new_clinician_profiles)
    clinician_profiles_inserted_record = new_clinician_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "clinician_profiles_inserted_record": clinician_profiles_inserted_record
        },
    }
    return res


async def put_clinician_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutClinicianProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    license_number: str = raw_data.license_number
    license_country: str = raw_data.license_country
    specialty: str = raw_data.specialty
    languages_spoken: str = raw_data.languages_spoken
    bio: str = raw_data.bio
    years_experience: Union[int, float] = raw_data.years_experience
    accepts_sliding_scale: Union[int, float] = raw_data.accepts_sliding_scale
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ClinicianProfiles)
    query = query.filter(and_(models.ClinicianProfiles.id == id))
    clinician_profiles_edited_record = query.first()

    if clinician_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "specialty": specialty,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
            "license_number": license_number,
            "license_country": license_country,
            "languages_spoken": languages_spoken,
            "years_experience": years_experience,
            "accepts_sliding_scale": accepts_sliding_scale,
        }.items():
            setattr(clinician_profiles_edited_record, key, value)

        db.commit()

        db.refresh(clinician_profiles_edited_record)

        clinician_profiles_edited_record = (
            clinician_profiles_edited_record.to_dict()
            if hasattr(clinician_profiles_edited_record, "to_dict")
            else vars(clinician_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clinician_profiles_edited_record": clinician_profiles_edited_record},
    }
    return res


async def delete_clinician_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ClinicianProfiles)
    query = query.filter(and_(models.ClinicianProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        clinician_profiles_deleted = record_to_delete.to_dict()
    else:
        clinician_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clinician_profiles_deleted": clinician_profiles_deleted},
    }
    return res


async def put_session_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionMessagesId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    sender_user_id: Union[int, float] = raw_data.sender_user_id
    message_body: str = raw_data.message_body
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    is_read: Union[int, float] = raw_data.is_read

    query = db.query(models.SessionMessages)
    query = query.filter(and_(models.SessionMessages.id == id))
    session_messages_edited_record = query.first()

    if session_messages_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "sent_at_dt": sent_at_dt,
            "session_id": session_id,
            "message_body": message_body,
            "sender_user_id": sender_user_id,
        }.items():
            setattr(session_messages_edited_record, key, value)

        db.commit()

        db.refresh(session_messages_edited_record)

        session_messages_edited_record = (
            session_messages_edited_record.to_dict()
            if hasattr(session_messages_edited_record, "to_dict")
            else vars(session_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_messages_edited_record": session_messages_edited_record},
    }
    return res


async def delete_session_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionMessages)
    query = query.filter(and_(models.SessionMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_messages_deleted = record_to_delete.to_dict()
    else:
        session_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_messages_deleted": session_messages_deleted},
    }
    return res


async def get_biometric_readings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BiometricReadings)
    query = query.filter(and_(models.BiometricReadings.id == id))

    biometric_readings_one = query.first()

    biometric_readings_one = (
        (
            biometric_readings_one.to_dict()
            if hasattr(biometric_readings_one, "to_dict")
            else vars(biometric_readings_one)
        )
        if biometric_readings_one
        else biometric_readings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"biometric_readings_one": biometric_readings_one},
    }
    return res


async def post_biometric_readings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBiometricReadings,
):
    profile_id: Union[int, float] = raw_data.profile_id
    source_device: str = raw_data.source_device
    reading_type: str = raw_data.reading_type
    value: float = raw_data.value
    unit: str = raw_data.unit
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "unit": unit,
        "value": value,
        "profile_id": profile_id,
        "reading_type": reading_type,
        "source_device": source_device,
        "recorded_at_dt": recorded_at_dt,
    }
    new_biometric_readings = models.BiometricReadings(**record_to_be_added)
    db.add(new_biometric_readings)
    db.commit()
    db.refresh(new_biometric_readings)
    biometric_readings_inserted_record = new_biometric_readings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "biometric_readings_inserted_record": biometric_readings_inserted_record
        },
    }
    return res


async def put_biometric_readings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBiometricReadingsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    source_device: str = raw_data.source_device
    reading_type: str = raw_data.reading_type
    value: float = raw_data.value
    unit: str = raw_data.unit
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.BiometricReadings)
    query = query.filter(and_(models.BiometricReadings.id == id))
    biometric_readings_edited_record = query.first()

    if biometric_readings_edited_record:
        for key, value in {
            "id": id,
            "unit": unit,
            "value": value,
            "profile_id": profile_id,
            "reading_type": reading_type,
            "source_device": source_device,
            "recorded_at_dt": recorded_at_dt,
        }.items():
            setattr(biometric_readings_edited_record, key, value)

        db.commit()

        db.refresh(biometric_readings_edited_record)

        biometric_readings_edited_record = (
            biometric_readings_edited_record.to_dict()
            if hasattr(biometric_readings_edited_record, "to_dict")
            else vars(biometric_readings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"biometric_readings_edited_record": biometric_readings_edited_record},
    }
    return res


async def get_peer_group_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.PeerGroupMessages)

    peer_group_messages_all = query.all()
    peer_group_messages_all = (
        [new_data.to_dict() for new_data in peer_group_messages_all]
        if peer_group_messages_all
        else peer_group_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"peer_group_messages_all": peer_group_messages_all},
    }
    return res


async def get_peer_group_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PeerGroupMessages)
    query = query.filter(and_(models.PeerGroupMessages.id == id))

    peer_group_messages_one = query.first()

    peer_group_messages_one = (
        (
            peer_group_messages_one.to_dict()
            if hasattr(peer_group_messages_one, "to_dict")
            else vars(peer_group_messages_one)
        )
        if peer_group_messages_one
        else peer_group_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"peer_group_messages_one": peer_group_messages_one},
    }
    return res


async def put_peer_group_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPeerGroupMessagesId,
):
    id: str = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    sender_user_id: Union[int, float] = raw_data.sender_user_id
    message_body: str = raw_data.message_body
    is_flagged: Union[int, float] = raw_data.is_flagged
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.PeerGroupMessages)
    query = query.filter(and_(models.PeerGroupMessages.id == id))
    peer_group_messages_edited_record = query.first()

    if peer_group_messages_edited_record:
        for key, value in {
            "id": id,
            "group_id": group_id,
            "is_flagged": is_flagged,
            "sent_at_dt": sent_at_dt,
            "message_body": message_body,
            "sender_user_id": sender_user_id,
        }.items():
            setattr(peer_group_messages_edited_record, key, value)

        db.commit()

        db.refresh(peer_group_messages_edited_record)

        peer_group_messages_edited_record = (
            peer_group_messages_edited_record.to_dict()
            if hasattr(peer_group_messages_edited_record, "to_dict")
            else vars(peer_group_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "peer_group_messages_edited_record": peer_group_messages_edited_record
        },
    }
    return res


async def delete_peer_group_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PeerGroupMessages)
    query = query.filter(and_(models.PeerGroupMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        peer_group_messages_deleted = record_to_delete.to_dict()
    else:
        peer_group_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"peer_group_messages_deleted": peer_group_messages_deleted},
    }
    return res


async def post_care_plans(
    request: Request,
    db: Session,
    raw_data: schemas.PostCarePlans,
):
    patient_user_id: Union[int, float] = raw_data.patient_user_id
    clinician_user_id: Union[int, float] = raw_data.clinician_user_id
    plan_summary: str = raw_data.plan_summary
    goals: str = raw_data.goals
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "goals": goals,
        "is_active": is_active,
        "plan_summary": plan_summary,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "patient_user_id": patient_user_id,
        "clinician_user_id": clinician_user_id,
    }
    new_care_plans = models.CarePlans(**record_to_be_added)
    db.add(new_care_plans)
    db.commit()
    db.refresh(new_care_plans)
    care_plans_inserted_record = new_care_plans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_plans_inserted_record": care_plans_inserted_record},
    }
    return res


async def get_journal_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.JournalEntries)

    journal_entries_all = query.all()
    journal_entries_all = (
        [new_data.to_dict() for new_data in journal_entries_all]
        if journal_entries_all
        else journal_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_all": journal_entries_all},
    }
    return res


async def get_journal_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JournalEntries)
    query = query.filter(and_(models.JournalEntries.id == id))

    journal_entries_one = query.first()

    journal_entries_one = (
        (
            journal_entries_one.to_dict()
            if hasattr(journal_entries_one, "to_dict")
            else vars(journal_entries_one)
        )
        if journal_entries_one
        else journal_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_one": journal_entries_one},
    }
    return res


async def post_journal_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostJournalEntries,
):
    user_id: Union[int, float] = raw_data.user_id
    content: str = raw_data.content
    mood_score: float = raw_data.mood_score
    ai_mood_insight: str = raw_data.ai_mood_insight
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tags": tags,
        "content": content,
        "user_id": user_id,
        "mood_score": mood_score,
        "created_at_dt": created_at_dt,
        "ai_mood_insight": ai_mood_insight,
    }
    new_journal_entries = models.JournalEntries(**record_to_be_added)
    db.add(new_journal_entries)
    db.commit()
    db.refresh(new_journal_entries)
    journal_entries_inserted_record = new_journal_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_inserted_record": journal_entries_inserted_record},
    }
    return res


async def put_journal_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutJournalEntriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    content: str = raw_data.content
    mood_score: float = raw_data.mood_score
    ai_mood_insight: str = raw_data.ai_mood_insight
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.JournalEntries)
    query = query.filter(and_(models.JournalEntries.id == id))
    journal_entries_edited_record = query.first()

    if journal_entries_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "content": content,
            "user_id": user_id,
            "mood_score": mood_score,
            "created_at_dt": created_at_dt,
            "ai_mood_insight": ai_mood_insight,
        }.items():
            setattr(journal_entries_edited_record, key, value)

        db.commit()

        db.refresh(journal_entries_edited_record)

        journal_entries_edited_record = (
            journal_entries_edited_record.to_dict()
            if hasattr(journal_entries_edited_record, "to_dict")
            else vars(journal_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_edited_record": journal_entries_edited_record},
    }
    return res


async def delete_journal_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JournalEntries)
    query = query.filter(and_(models.JournalEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        journal_entries_deleted = record_to_delete.to_dict()
    else:
        journal_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_deleted": journal_entries_deleted},
    }
    return res


async def get_health_alerts(
    request: Request,
    db: Session,
):

    query = db.query(models.HealthAlerts)

    health_alerts_all = query.all()
    health_alerts_all = (
        [new_data.to_dict() for new_data in health_alerts_all]
        if health_alerts_all
        else health_alerts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_alerts_all": health_alerts_all},
    }
    return res


async def get_health_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HealthAlerts)
    query = query.filter(and_(models.HealthAlerts.id == id))

    health_alerts_one = query.first()

    health_alerts_one = (
        (
            health_alerts_one.to_dict()
            if hasattr(health_alerts_one, "to_dict")
            else vars(health_alerts_one)
        )
        if health_alerts_one
        else health_alerts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_alerts_one": health_alerts_one},
    }
    return res


async def post_health_alerts(
    request: Request,
    db: Session,
    raw_data: schemas.PostHealthAlerts,
):
    user_id: Union[int, float] = raw_data.user_id
    alert_type: str = raw_data.alert_type
    severity: str = raw_data.severity
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    is_dismissed: Union[int, float] = raw_data.is_dismissed
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "severity": severity,
        "alert_type": alert_type,
        "read_at_dt": read_at_dt,
        "is_dismissed": is_dismissed,
        "triggered_at_dt": triggered_at_dt,
    }
    new_health_alerts = models.HealthAlerts(**record_to_be_added)
    db.add(new_health_alerts)
    db.commit()
    db.refresh(new_health_alerts)
    health_alerts_inserted_record = new_health_alerts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_alerts_inserted_record": health_alerts_inserted_record},
    }
    return res


async def put_health_alerts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHealthAlertsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    alert_type: str = raw_data.alert_type
    severity: str = raw_data.severity
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    is_dismissed: Union[int, float] = raw_data.is_dismissed
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    query = db.query(models.HealthAlerts)
    query = query.filter(and_(models.HealthAlerts.id == id))
    health_alerts_edited_record = query.first()

    if health_alerts_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "severity": severity,
            "alert_type": alert_type,
            "read_at_dt": read_at_dt,
            "is_dismissed": is_dismissed,
            "triggered_at_dt": triggered_at_dt,
        }.items():
            setattr(health_alerts_edited_record, key, value)

        db.commit()

        db.refresh(health_alerts_edited_record)

        health_alerts_edited_record = (
            health_alerts_edited_record.to_dict()
            if hasattr(health_alerts_edited_record, "to_dict")
            else vars(health_alerts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_alerts_edited_record": health_alerts_edited_record},
    }
    return res


async def put_care_plans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCarePlansId,
):
    id: str = raw_data.id
    patient_user_id: Union[int, float] = raw_data.patient_user_id
    clinician_user_id: Union[int, float] = raw_data.clinician_user_id
    plan_summary: str = raw_data.plan_summary
    goals: str = raw_data.goals
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CarePlans)
    query = query.filter(and_(models.CarePlans.id == id))
    care_plans_edited_record = query.first()

    if care_plans_edited_record:
        for key, value in {
            "id": id,
            "goals": goals,
            "is_active": is_active,
            "plan_summary": plan_summary,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "patient_user_id": patient_user_id,
            "clinician_user_id": clinician_user_id,
        }.items():
            setattr(care_plans_edited_record, key, value)

        db.commit()

        db.refresh(care_plans_edited_record)

        care_plans_edited_record = (
            care_plans_edited_record.to_dict()
            if hasattr(care_plans_edited_record, "to_dict")
            else vars(care_plans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_plans_edited_record": care_plans_edited_record},
    }
    return res


async def delete_care_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CarePlans)
    query = query.filter(and_(models.CarePlans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        care_plans_deleted = record_to_delete.to_dict()
    else:
        care_plans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_plans_deleted": care_plans_deleted},
    }
    return res


async def delete_biometric_readings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BiometricReadings)
    query = query.filter(and_(models.BiometricReadings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        biometric_readings_deleted = record_to_delete.to_dict()
    else:
        biometric_readings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"biometric_readings_deleted": biometric_readings_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def put_patient_clinician_assignments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPatientClinicianAssignmentsId,
):
    id: str = raw_data.id
    patient_user_id: Union[int, float] = raw_data.patient_user_id
    clinician_user_id: Union[int, float] = raw_data.clinician_user_id
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    consent_given: Union[int, float] = raw_data.consent_given

    query = db.query(models.PatientClinicianAssignments)
    query = query.filter(and_(models.PatientClinicianAssignments.id == id))
    patient_clinician_assignments_edited_record = query.first()

    if patient_clinician_assignments_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "consent_given": consent_given,
            "assigned_at_dt": assigned_at_dt,
            "patient_user_id": patient_user_id,
            "clinician_user_id": clinician_user_id,
        }.items():
            setattr(patient_clinician_assignments_edited_record, key, value)

        db.commit()

        db.refresh(patient_clinician_assignments_edited_record)

        patient_clinician_assignments_edited_record = (
            patient_clinician_assignments_edited_record.to_dict()
            if hasattr(patient_clinician_assignments_edited_record, "to_dict")
            else vars(patient_clinician_assignments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "patient_clinician_assignments_edited_record": patient_clinician_assignments_edited_record
        },
    }
    return res


async def delete_patient_clinician_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PatientClinicianAssignments)
    query = query.filter(and_(models.PatientClinicianAssignments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        patient_clinician_assignments_deleted = record_to_delete.to_dict()
    else:
        patient_clinician_assignments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "patient_clinician_assignments_deleted": patient_clinician_assignments_deleted
        },
    }
    return res


async def get_therapy_programs(
    request: Request,
    db: Session,
):

    query = db.query(models.TherapyPrograms)

    therapy_programs_all = query.all()
    therapy_programs_all = (
        [new_data.to_dict() for new_data in therapy_programs_all]
        if therapy_programs_all
        else therapy_programs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"therapy_programs_all": therapy_programs_all},
    }
    return res


async def get_therapy_programs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TherapyPrograms)
    query = query.filter(and_(models.TherapyPrograms.id == id))

    therapy_programs_one = query.first()

    therapy_programs_one = (
        (
            therapy_programs_one.to_dict()
            if hasattr(therapy_programs_one, "to_dict")
            else vars(therapy_programs_one)
        )
        if therapy_programs_one
        else therapy_programs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"therapy_programs_one": therapy_programs_one},
    }
    return res


async def delete_health_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HealthAlerts)
    query = query.filter(and_(models.HealthAlerts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        health_alerts_deleted = record_to_delete.to_dict()
    else:
        health_alerts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_alerts_deleted": health_alerts_deleted},
    }
    return res


async def put_genetic_data_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGeneticDataRecordsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    provider: str = raw_data.provider
    data_reference: str = raw_data.data_reference
    medication_sensitivities: str = raw_data.medication_sensitivities
    linked_at_dt: str = convert_to_datetime(raw_data.linked_at_dt)

    query = db.query(models.GeneticDataRecords)
    query = query.filter(and_(models.GeneticDataRecords.id == id))
    genetic_data_records_edited_record = query.first()

    if genetic_data_records_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "provider": provider,
            "linked_at_dt": linked_at_dt,
            "data_reference": data_reference,
            "medication_sensitivities": medication_sensitivities,
        }.items():
            setattr(genetic_data_records_edited_record, key, value)

        db.commit()

        db.refresh(genetic_data_records_edited_record)

        genetic_data_records_edited_record = (
            genetic_data_records_edited_record.to_dict()
            if hasattr(genetic_data_records_edited_record, "to_dict")
            else vars(genetic_data_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "genetic_data_records_edited_record": genetic_data_records_edited_record
        },
    }
    return res


async def delete_genetic_data_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GeneticDataRecords)
    query = query.filter(and_(models.GeneticDataRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        genetic_data_records_deleted = record_to_delete.to_dict()
    else:
        genetic_data_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"genetic_data_records_deleted": genetic_data_records_deleted},
    }
    return res


async def get_health_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HealthProfiles)
    query = query.filter(and_(models.HealthProfiles.id == id))

    health_profiles_one = query.first()

    health_profiles_one = (
        (
            health_profiles_one.to_dict()
            if hasattr(health_profiles_one, "to_dict")
            else vars(health_profiles_one)
        )
        if health_profiles_one
        else health_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_profiles_one": health_profiles_one},
    }
    return res


async def post_health_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostHealthProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    mental_health_score: float = raw_data.mental_health_score
    current_diagnoses: str = raw_data.current_diagnoses
    medications: str = raw_data.medications
    wearable_device_id: str = raw_data.wearable_device_id
    genetic_data_linked: Union[int, float] = raw_data.genetic_data_linked
    last_assessment_dt: str = convert_to_datetime(raw_data.last_assessment_dt)

    record_to_be_added = {
        "user_id": user_id,
        "medications": medications,
        "current_diagnoses": current_diagnoses,
        "last_assessment_dt": last_assessment_dt,
        "wearable_device_id": wearable_device_id,
        "genetic_data_linked": genetic_data_linked,
        "mental_health_score": mental_health_score,
    }
    new_health_profiles = models.HealthProfiles(**record_to_be_added)
    db.add(new_health_profiles)
    db.commit()
    db.refresh(new_health_profiles)
    health_profiles_inserted_record = new_health_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_profiles_inserted_record": health_profiles_inserted_record},
    }
    return res


async def put_health_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHealthProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    mental_health_score: float = raw_data.mental_health_score
    current_diagnoses: str = raw_data.current_diagnoses
    medications: str = raw_data.medications
    wearable_device_id: str = raw_data.wearable_device_id
    genetic_data_linked: Union[int, float] = raw_data.genetic_data_linked
    last_assessment_dt: str = convert_to_datetime(raw_data.last_assessment_dt)

    query = db.query(models.HealthProfiles)
    query = query.filter(and_(models.HealthProfiles.id == id))
    health_profiles_edited_record = query.first()

    if health_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "medications": medications,
            "current_diagnoses": current_diagnoses,
            "last_assessment_dt": last_assessment_dt,
            "wearable_device_id": wearable_device_id,
            "genetic_data_linked": genetic_data_linked,
            "mental_health_score": mental_health_score,
        }.items():
            setattr(health_profiles_edited_record, key, value)

        db.commit()

        db.refresh(health_profiles_edited_record)

        health_profiles_edited_record = (
            health_profiles_edited_record.to_dict()
            if hasattr(health_profiles_edited_record, "to_dict")
            else vars(health_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_profiles_edited_record": health_profiles_edited_record},
    }
    return res


async def delete_health_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HealthProfiles)
    query = query.filter(and_(models.HealthProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        health_profiles_deleted = record_to_delete.to_dict()
    else:
        health_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_profiles_deleted": health_profiles_deleted},
    }
    return res


async def get_referrals(
    request: Request,
    db: Session,
):

    query = db.query(models.Referrals)

    referrals_all = query.all()
    referrals_all = (
        [new_data.to_dict() for new_data in referrals_all]
        if referrals_all
        else referrals_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_all": referrals_all},
    }
    return res


async def get_referrals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Referrals)
    query = query.filter(and_(models.Referrals.id == id))

    referrals_one = query.first()

    referrals_one = (
        (
            referrals_one.to_dict()
            if hasattr(referrals_one, "to_dict")
            else vars(referrals_one)
        )
        if referrals_one
        else referrals_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_one": referrals_one},
    }
    return res


async def post_referrals(
    request: Request,
    db: Session,
    raw_data: schemas.PostReferrals,
):
    patient_user_id: Union[int, float] = raw_data.patient_user_id
    referring_clinician_id: Union[int, float] = raw_data.referring_clinician_id
    referred_clinician_id: Union[int, float] = raw_data.referred_clinician_id
    reason: str = raw_data.reason
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "reason": reason,
        "status": status,
        "created_at_dt": created_at_dt,
        "patient_user_id": patient_user_id,
        "referred_clinician_id": referred_clinician_id,
        "referring_clinician_id": referring_clinician_id,
    }
    new_referrals = models.Referrals(**record_to_be_added)
    db.add(new_referrals)
    db.commit()
    db.refresh(new_referrals)
    referrals_inserted_record = new_referrals.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_inserted_record": referrals_inserted_record},
    }
    return res


async def put_referrals_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReferralsId,
):
    id: str = raw_data.id
    patient_user_id: Union[int, float] = raw_data.patient_user_id
    referring_clinician_id: Union[int, float] = raw_data.referring_clinician_id
    referred_clinician_id: Union[int, float] = raw_data.referred_clinician_id
    reason: str = raw_data.reason
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Referrals)
    query = query.filter(and_(models.Referrals.id == id))
    referrals_edited_record = query.first()

    if referrals_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "status": status,
            "created_at_dt": created_at_dt,
            "patient_user_id": patient_user_id,
            "referred_clinician_id": referred_clinician_id,
            "referring_clinician_id": referring_clinician_id,
        }.items():
            setattr(referrals_edited_record, key, value)

        db.commit()

        db.refresh(referrals_edited_record)

        referrals_edited_record = (
            referrals_edited_record.to_dict()
            if hasattr(referrals_edited_record, "to_dict")
            else vars(referrals_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_edited_record": referrals_edited_record},
    }
    return res


async def delete_referrals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Referrals)
    query = query.filter(and_(models.Referrals.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        referrals_deleted = record_to_delete.to_dict()
    else:
        referrals_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_deleted": referrals_deleted},
    }
    return res


async def put_therapy_program_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTherapyProgramTasksId,
):
    id: str = raw_data.id
    therapy_program_id: Union[int, float] = raw_data.therapy_program_id
    day_number: Union[int, float] = raw_data.day_number
    task_title: str = raw_data.task_title
    task_type: str = raw_data.task_type
    content: str = raw_data.content
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.TherapyProgramTasks)
    query = query.filter(and_(models.TherapyProgramTasks.id == id))
    therapy_program_tasks_edited_record = query.first()

    if therapy_program_tasks_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "task_type": task_type,
            "day_number": day_number,
            "task_title": task_title,
            "is_completed": is_completed,
            "completed_at_dt": completed_at_dt,
            "therapy_program_id": therapy_program_id,
        }.items():
            setattr(therapy_program_tasks_edited_record, key, value)

        db.commit()

        db.refresh(therapy_program_tasks_edited_record)

        therapy_program_tasks_edited_record = (
            therapy_program_tasks_edited_record.to_dict()
            if hasattr(therapy_program_tasks_edited_record, "to_dict")
            else vars(therapy_program_tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "therapy_program_tasks_edited_record": therapy_program_tasks_edited_record
        },
    }
    return res


async def delete_therapy_program_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TherapyProgramTasks)
    query = query.filter(and_(models.TherapyProgramTasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        therapy_program_tasks_deleted = record_to_delete.to_dict()
    else:
        therapy_program_tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"therapy_program_tasks_deleted": therapy_program_tasks_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_wearable_devices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WearableDevices)
    query = query.filter(and_(models.WearableDevices.id == id))

    wearable_devices_one = query.first()

    wearable_devices_one = (
        (
            wearable_devices_one.to_dict()
            if hasattr(wearable_devices_one, "to_dict")
            else vars(wearable_devices_one)
        )
        if wearable_devices_one
        else wearable_devices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wearable_devices_one": wearable_devices_one},
    }
    return res


async def post_wearable_devices(
    request: Request,
    db: Session,
    raw_data: schemas.PostWearableDevices,
):
    user_id: Union[int, float] = raw_data.user_id
    device_name: str = raw_data.device_name
    device_model: str = raw_data.device_model
    integration_source: str = raw_data.integration_source
    external_device_id: str = raw_data.external_device_id
    is_active: Union[int, float] = raw_data.is_active
    connected_at_dt: str = convert_to_datetime(raw_data.connected_at_dt)
    last_sync_at_dt: str = convert_to_datetime(raw_data.last_sync_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_active": is_active,
        "device_name": device_name,
        "device_model": device_model,
        "connected_at_dt": connected_at_dt,
        "last_sync_at_dt": last_sync_at_dt,
        "external_device_id": external_device_id,
        "integration_source": integration_source,
    }
    new_wearable_devices = models.WearableDevices(**record_to_be_added)
    db.add(new_wearable_devices)
    db.commit()
    db.refresh(new_wearable_devices)
    wearable_devices_inserted_record = new_wearable_devices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wearable_devices_inserted_record": wearable_devices_inserted_record},
    }
    return res


async def put_wearable_devices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWearableDevicesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    device_name: str = raw_data.device_name
    device_model: str = raw_data.device_model
    integration_source: str = raw_data.integration_source
    external_device_id: str = raw_data.external_device_id
    is_active: Union[int, float] = raw_data.is_active
    connected_at_dt: str = convert_to_datetime(raw_data.connected_at_dt)
    last_sync_at_dt: str = convert_to_datetime(raw_data.last_sync_at_dt)

    query = db.query(models.WearableDevices)
    query = query.filter(and_(models.WearableDevices.id == id))
    wearable_devices_edited_record = query.first()

    if wearable_devices_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_active": is_active,
            "device_name": device_name,
            "device_model": device_model,
            "connected_at_dt": connected_at_dt,
            "last_sync_at_dt": last_sync_at_dt,
            "external_device_id": external_device_id,
            "integration_source": integration_source,
        }.items():
            setattr(wearable_devices_edited_record, key, value)

        db.commit()

        db.refresh(wearable_devices_edited_record)

        wearable_devices_edited_record = (
            wearable_devices_edited_record.to_dict()
            if hasattr(wearable_devices_edited_record, "to_dict")
            else vars(wearable_devices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wearable_devices_edited_record": wearable_devices_edited_record},
    }
    return res


async def delete_wearable_devices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WearableDevices)
    query = query.filter(and_(models.WearableDevices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wearable_devices_deleted = record_to_delete.to_dict()
    else:
        wearable_devices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wearable_devices_deleted": wearable_devices_deleted},
    }
    return res


async def put_therapy_programs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTherapyProgramsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    program_type: str = raw_data.program_type
    completion_percentage: float = raw_data.completion_percentage
    current_day: Union[int, float] = raw_data.current_day
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    last_activity_at_dt: str = convert_to_datetime(raw_data.last_activity_at_dt)

    query = db.query(models.TherapyPrograms)
    query = query.filter(and_(models.TherapyPrograms.id == id))
    therapy_programs_edited_record = query.first()

    if therapy_programs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "current_day": current_day,
            "program_type": program_type,
            "started_at_dt": started_at_dt,
            "last_activity_at_dt": last_activity_at_dt,
            "completion_percentage": completion_percentage,
        }.items():
            setattr(therapy_programs_edited_record, key, value)

        db.commit()

        db.refresh(therapy_programs_edited_record)

        therapy_programs_edited_record = (
            therapy_programs_edited_record.to_dict()
            if hasattr(therapy_programs_edited_record, "to_dict")
            else vars(therapy_programs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"therapy_programs_edited_record": therapy_programs_edited_record},
    }
    return res


async def delete_therapy_programs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TherapyPrograms)
    query = query.filter(and_(models.TherapyPrograms.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        therapy_programs_deleted = record_to_delete.to_dict()
    else:
        therapy_programs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"therapy_programs_deleted": therapy_programs_deleted},
    }
    return res
