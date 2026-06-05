from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AccessSubsidyPrograms(BaseModel):
    program_name: str
    partner_org: Optional[str]=None
    country: Optional[str]=None
    discount_percentage: float
    eligibility_criteria: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadAccessSubsidyPrograms(BaseModel):
    program_name: str
    partner_org: Optional[str]=None
    country: Optional[str]=None
    discount_percentage: float
    eligibility_criteria: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BiometricReadings(BaseModel):
    profile_id: int
    source_device: Optional[str]=None
    reading_type: str
    value: float
    unit: Optional[str]=None
    recorded_at_dt: Any


class ReadBiometricReadings(BaseModel):
    profile_id: int
    source_device: Optional[str]=None
    reading_type: str
    value: float
    unit: Optional[str]=None
    recorded_at_dt: Any
    class Config:
        from_attributes = True


class CarePlans(BaseModel):
    patient_user_id: int
    clinician_user_id: int
    plan_summary: str
    goals: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCarePlans(BaseModel):
    patient_user_id: int
    clinician_user_id: int
    plan_summary: str
    goals: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ClinicianProfiles(BaseModel):
    user_id: int
    license_number: str
    license_country: str
    specialty: Optional[str]=None
    languages_spoken: Optional[str]=None
    bio: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    accepts_sliding_scale: int
    is_verified: int
    created_at_dt: Optional[Any]=None


class ReadClinicianProfiles(BaseModel):
    user_id: int
    license_number: str
    license_country: str
    specialty: Optional[str]=None
    languages_spoken: Optional[str]=None
    bio: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    accepts_sliding_scale: int
    is_verified: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GeneticDataRecords(BaseModel):
    user_id: int
    provider: Optional[str]=None
    data_reference: str
    medication_sensitivities: Optional[str]=None
    linked_at_dt: Any


class ReadGeneticDataRecords(BaseModel):
    user_id: int
    provider: Optional[str]=None
    data_reference: str
    medication_sensitivities: Optional[str]=None
    linked_at_dt: Any
    class Config:
        from_attributes = True


class HealthAlerts(BaseModel):
    user_id: int
    alert_type: str
    severity: str
    title: str
    body: str
    is_read: int
    is_dismissed: int
    triggered_at_dt: Any
    read_at_dt: Optional[Any]=None


class ReadHealthAlerts(BaseModel):
    user_id: int
    alert_type: str
    severity: str
    title: str
    body: str
    is_read: int
    is_dismissed: int
    triggered_at_dt: Any
    read_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HealthProfiles(BaseModel):
    user_id: int
    mental_health_score: Optional[float]=None
    current_diagnoses: Optional[str]=None
    medications: Optional[str]=None
    wearable_device_id: Optional[str]=None
    genetic_data_linked: int
    last_assessment_dt: Optional[Any]=None


class ReadHealthProfiles(BaseModel):
    user_id: int
    mental_health_score: Optional[float]=None
    current_diagnoses: Optional[str]=None
    medications: Optional[str]=None
    wearable_device_id: Optional[str]=None
    genetic_data_linked: int
    last_assessment_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class JournalEntries(BaseModel):
    user_id: int
    content: str
    mood_score: Optional[float]=None
    ai_mood_insight: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadJournalEntries(BaseModel):
    user_id: int
    content: str
    mood_score: Optional[float]=None
    ai_mood_insight: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MentalHealthAssessments(BaseModel):
    user_id: int
    assessment_type: str
    raw_responses: str
    total_score: float
    severity_level: str
    care_pathway_recommendation: Optional[str]=None
    completed_at_dt: Any


class ReadMentalHealthAssessments(BaseModel):
    user_id: int
    assessment_type: str
    raw_responses: str
    total_score: float
    severity_level: str
    care_pathway_recommendation: Optional[str]=None
    completed_at_dt: Any
    class Config:
        from_attributes = True


class MoodCheckins(BaseModel):
    user_id: int
    mood_score: float
    energy_level: Optional[float]=None
    anxiety_level: Optional[float]=None
    notes: Optional[str]=None
    triggered_by: Optional[str]=None
    checked_in_at_dt: Any


class ReadMoodCheckins(BaseModel):
    user_id: int
    mood_score: float
    energy_level: Optional[float]=None
    anxiety_level: Optional[float]=None
    notes: Optional[str]=None
    triggered_by: Optional[str]=None
    checked_in_at_dt: Any
    class Config:
        from_attributes = True


class OutbreakAlerts(BaseModel):
    country: str
    region: Optional[str]=None
    disease_name: str
    risk_level: str
    description: str
    recommended_actions: Optional[str]=None
    source_url: Optional[str]=None
    is_active: int
    reported_at_dt: Any
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadOutbreakAlerts(BaseModel):
    country: str
    region: Optional[str]=None
    disease_name: str
    risk_level: str
    description: str
    recommended_actions: Optional[str]=None
    source_url: Optional[str]=None
    is_active: int
    reported_at_dt: Any
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PatientClinicianAssignments(BaseModel):
    patient_user_id: int
    clinician_user_id: int
    assigned_at_dt: Any
    is_active: int
    consent_given: int


class ReadPatientClinicianAssignments(BaseModel):
    patient_user_id: int
    clinician_user_id: int
    assigned_at_dt: Any
    is_active: int
    consent_given: int
    class Config:
        from_attributes = True


class PeerGroupMemberships(BaseModel):
    group_id: int
    user_id: int
    joined_at_dt: Any
    is_active: int


class ReadPeerGroupMemberships(BaseModel):
    group_id: int
    user_id: int
    joined_at_dt: Any
    is_active: int
    class Config:
        from_attributes = True


class PeerGroupMessages(BaseModel):
    group_id: int
    sender_user_id: int
    message_body: str
    is_flagged: int
    sent_at_dt: Any


class ReadPeerGroupMessages(BaseModel):
    group_id: int
    sender_user_id: int
    message_body: str
    is_flagged: int
    sent_at_dt: Any
    class Config:
        from_attributes = True


class PeerSupportGroups(BaseModel):
    name: str
    description: Optional[str]=None
    topic: Optional[str]=None
    moderator_user_id: int
    is_active: int
    max_members: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPeerSupportGroups(BaseModel):
    name: str
    description: Optional[str]=None
    topic: Optional[str]=None
    moderator_user_id: int
    is_active: int
    max_members: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Referrals(BaseModel):
    patient_user_id: int
    referring_clinician_id: int
    referred_clinician_id: int
    reason: str
    status: str
    created_at_dt: Optional[Any]=None


class ReadReferrals(BaseModel):
    patient_user_id: int
    referring_clinician_id: int
    referred_clinician_id: int
    reason: str
    status: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SessionMessages(BaseModel):
    session_id: int
    sender_user_id: int
    message_body: str
    sent_at_dt: Any
    is_read: int


class ReadSessionMessages(BaseModel):
    session_id: int
    sender_user_id: int
    message_body: str
    sent_at_dt: Any
    is_read: int
    class Config:
        from_attributes = True


class SessionNotes(BaseModel):
    session_id: int
    clinician_user_id: int
    soap_subjective: Optional[str]=None
    soap_objective: Optional[str]=None
    soap_assessment: Optional[str]=None
    soap_plan: Optional[str]=None
    follow_up_task: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSessionNotes(BaseModel):
    session_id: int
    clinician_user_id: int
    soap_subjective: Optional[str]=None
    soap_objective: Optional[str]=None
    soap_assessment: Optional[str]=None
    soap_plan: Optional[str]=None
    follow_up_task: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sessions(BaseModel):
    patient_user_id: int
    clinician_user_id: int
    session_type: str
    status: str
    scheduled_at_dt: Any
    ended_at_dt: Optional[Any]=None
    notes: Optional[str]=None
    recording_url: Optional[str]=None
    recording_consent: int
    created_at_dt: Optional[Any]=None


class ReadSessions(BaseModel):
    patient_user_id: int
    clinician_user_id: int
    session_type: str
    status: str
    scheduled_at_dt: Any
    ended_at_dt: Optional[Any]=None
    notes: Optional[str]=None
    recording_url: Optional[str]=None
    recording_consent: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subscriptions(BaseModel):
    user_id: int
    tier: str
    price_per_month: float
    currency: str
    is_active: int
    started_at_dt: Any
    expires_at_dt: Optional[Any]=None
    subsidy_program_id: Optional[Union[int, float]]=None


class ReadSubscriptions(BaseModel):
    user_id: int
    tier: str
    price_per_month: float
    currency: str
    is_active: int
    started_at_dt: Any
    expires_at_dt: Optional[Any]=None
    subsidy_program_id: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class TherapyProgramTasks(BaseModel):
    therapy_program_id: int
    day_number: int
    task_title: str
    task_type: str
    content: str
    is_completed: int
    completed_at_dt: Optional[Any]=None


class ReadTherapyProgramTasks(BaseModel):
    therapy_program_id: int
    day_number: int
    task_title: str
    task_type: str
    content: str
    is_completed: int
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TherapyPrograms(BaseModel):
    user_id: int
    program_type: str
    completion_percentage: float
    current_day: int
    started_at_dt: Optional[Any]=None
    last_activity_at_dt: Optional[Any]=None


class ReadTherapyPrograms(BaseModel):
    user_id: int
    program_type: str
    completion_percentage: float
    current_day: int
    started_at_dt: Optional[Any]=None
    last_activity_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WearableDevices(BaseModel):
    user_id: int
    device_name: str
    device_model: Optional[str]=None
    integration_source: Optional[str]=None
    external_device_id: Optional[str]=None
    is_active: int
    connected_at_dt: Any
    last_sync_at_dt: Optional[Any]=None


class ReadWearableDevices(BaseModel):
    user_id: int
    device_name: str
    device_model: Optional[str]=None
    integration_source: Optional[str]=None
    external_device_id: Optional[str]=None
    is_active: int
    connected_at_dt: Any
    last_sync_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostOutbreakAlerts(BaseModel):
    country: str = Field(..., max_length=100)
    region: Optional[str]=None
    disease_name: str = Field(..., max_length=255)
    risk_level: str = Field(..., max_length=20)
    description: str = Field(..., max_length=100)
    recommended_actions: Optional[str]=None
    source_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    reported_at_dt: str = Field(..., max_length=100)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGeneticDataRecords(BaseModel):
    user_id: Union[int, float] = Field(...)
    provider: Optional[str]=None
    data_reference: str = Field(..., max_length=500)
    medication_sensitivities: Optional[str]=None
    linked_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSessions(BaseModel):
    patient_user_id: Union[int, float] = Field(...)
    clinician_user_id: Union[int, float] = Field(...)
    session_type: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    scheduled_at_dt: str = Field(..., max_length=100)
    ended_at_dt: Optional[str]=None
    notes: Optional[str]=None
    recording_url: Optional[str]=None
    recording_consent: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMoodCheckins(BaseModel):
    user_id: Union[int, float] = Field(...)
    mood_score: Any = Field(...)
    energy_level: Optional[Any]=None
    anxiety_level: Optional[Any]=None
    notes: Optional[str]=None
    triggered_by: Optional[str]=None
    checked_in_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPeerGroupMessages(BaseModel):
    group_id: Union[int, float] = Field(...)
    sender_user_id: Union[int, float] = Field(...)
    message_body: str = Field(..., max_length=100)
    is_flagged: Union[int, float] = Field(...)
    sent_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPatientClinicianAssignments(BaseModel):
    patient_user_id: Union[int, float] = Field(...)
    clinician_user_id: Union[int, float] = Field(...)
    assigned_at_dt: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    consent_given: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostAccessSubsidyPrograms(BaseModel):
    program_name: str = Field(..., max_length=255)
    partner_org: Optional[str]=None
    country: Optional[str]=None
    discount_percentage: Any = Field(...)
    eligibility_criteria: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAccessSubsidyProgramsId(BaseModel):
    id: str = Field(..., max_length=100)
    program_name: str = Field(..., max_length=255)
    partner_org: Optional[str]=None
    country: Optional[str]=None
    discount_percentage: Any = Field(...)
    eligibility_criteria: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessionMessages(BaseModel):
    session_id: Union[int, float] = Field(...)
    sender_user_id: Union[int, float] = Field(...)
    message_body: str = Field(..., max_length=100)
    sent_at_dt: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostMentalHealthAssessments(BaseModel):
    user_id: Union[int, float] = Field(...)
    assessment_type: str = Field(..., max_length=20)
    raw_responses: str = Field(..., max_length=100)
    total_score: Any = Field(...)
    severity_level: str = Field(..., max_length=20)
    care_pathway_recommendation: Optional[str]=None
    completed_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutMentalHealthAssessmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    assessment_type: str = Field(..., max_length=20)
    raw_responses: str = Field(..., max_length=100)
    total_score: Any = Field(...)
    severity_level: str = Field(..., max_length=20)
    care_pathway_recommendation: Optional[str]=None
    completed_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostTherapyPrograms(BaseModel):
    user_id: Union[int, float] = Field(...)
    program_type: str = Field(..., max_length=30)
    completion_percentage: Any = Field(...)
    current_day: Union[int, float] = Field(...)
    started_at_dt: Optional[str]=None
    last_activity_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMoodCheckinsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    mood_score: Any = Field(...)
    energy_level: Optional[Any]=None
    anxiety_level: Optional[Any]=None
    notes: Optional[str]=None
    triggered_by: Optional[str]=None
    checked_in_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostTherapyProgramTasks(BaseModel):
    therapy_program_id: Union[int, float] = Field(...)
    day_number: Union[int, float] = Field(...)
    task_title: str = Field(..., max_length=255)
    task_type: str = Field(..., max_length=30)
    content: str = Field(..., max_length=100)
    is_completed: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOutbreakAlertsId(BaseModel):
    id: str = Field(..., max_length=100)
    country: str = Field(..., max_length=100)
    region: Optional[str]=None
    disease_name: str = Field(..., max_length=255)
    risk_level: str = Field(..., max_length=20)
    description: str = Field(..., max_length=100)
    recommended_actions: Optional[str]=None
    source_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    reported_at_dt: str = Field(..., max_length=100)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPeerSupportGroups(BaseModel):
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    topic: Optional[str]=None
    moderator_user_id: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    max_members: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPeerSupportGroupsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    topic: Optional[str]=None
    moderator_user_id: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    max_members: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubscriptions(BaseModel):
    user_id: Union[int, float] = Field(...)
    tier: str = Field(..., max_length=30)
    price_per_month: Any = Field(...)
    currency: str = Field(..., max_length=10)
    is_active: Union[int, float] = Field(...)
    started_at_dt: str = Field(..., max_length=100)
    expires_at_dt: Optional[str]=None
    subsidy_program_id: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    tier: str = Field(..., max_length=30)
    price_per_month: Any = Field(...)
    currency: str = Field(..., max_length=10)
    is_active: Union[int, float] = Field(...)
    started_at_dt: str = Field(..., max_length=100)
    expires_at_dt: Optional[str]=None
    subsidy_program_id: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostPeerGroupMemberships(BaseModel):
    group_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    joined_at_dt: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutPeerGroupMembershipsId(BaseModel):
    id: str = Field(..., max_length=100)
    group_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    joined_at_dt: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostSessionNotes(BaseModel):
    session_id: Union[int, float] = Field(...)
    clinician_user_id: Union[int, float] = Field(...)
    soap_subjective: Optional[str]=None
    soap_objective: Optional[str]=None
    soap_assessment: Optional[str]=None
    soap_plan: Optional[str]=None
    follow_up_task: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    clinician_user_id: Union[int, float] = Field(...)
    soap_subjective: Optional[str]=None
    soap_objective: Optional[str]=None
    soap_assessment: Optional[str]=None
    soap_plan: Optional[str]=None
    follow_up_task: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_user_id: Union[int, float] = Field(...)
    clinician_user_id: Union[int, float] = Field(...)
    session_type: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    scheduled_at_dt: str = Field(..., max_length=100)
    ended_at_dt: Optional[str]=None
    notes: Optional[str]=None
    recording_url: Optional[str]=None
    recording_consent: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostClinicianProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    license_number: str = Field(..., max_length=100)
    license_country: str = Field(..., max_length=100)
    specialty: Optional[str]=None
    languages_spoken: Optional[str]=None
    bio: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    accepts_sliding_scale: Union[int, float] = Field(...)
    is_verified: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutClinicianProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    license_number: str = Field(..., max_length=100)
    license_country: str = Field(..., max_length=100)
    specialty: Optional[str]=None
    languages_spoken: Optional[str]=None
    bio: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    accepts_sliding_scale: Union[int, float] = Field(...)
    is_verified: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    sender_user_id: Union[int, float] = Field(...)
    message_body: str = Field(..., max_length=100)
    sent_at_dt: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostBiometricReadings(BaseModel):
    profile_id: Union[int, float] = Field(...)
    source_device: Optional[str]=None
    reading_type: str = Field(..., max_length=30)
    value: Any = Field(...)
    unit: Optional[str]=None
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutBiometricReadingsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    source_device: Optional[str]=None
    reading_type: str = Field(..., max_length=30)
    value: Any = Field(...)
    unit: Optional[str]=None
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutPeerGroupMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    group_id: Union[int, float] = Field(...)
    sender_user_id: Union[int, float] = Field(...)
    message_body: str = Field(..., max_length=100)
    is_flagged: Union[int, float] = Field(...)
    sent_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCarePlans(BaseModel):
    patient_user_id: Union[int, float] = Field(...)
    clinician_user_id: Union[int, float] = Field(...)
    plan_summary: str = Field(..., max_length=100)
    goals: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostJournalEntries(BaseModel):
    user_id: Union[int, float] = Field(...)
    content: str = Field(..., max_length=100)
    mood_score: Optional[Any]=None
    ai_mood_insight: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutJournalEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    content: str = Field(..., max_length=100)
    mood_score: Optional[Any]=None
    ai_mood_insight: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHealthAlerts(BaseModel):
    user_id: Union[int, float] = Field(...)
    alert_type: str = Field(..., max_length=30)
    severity: str = Field(..., max_length=20)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    is_dismissed: Union[int, float] = Field(...)
    triggered_at_dt: str = Field(..., max_length=100)
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHealthAlertsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    alert_type: str = Field(..., max_length=30)
    severity: str = Field(..., max_length=20)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    is_dismissed: Union[int, float] = Field(...)
    triggered_at_dt: str = Field(..., max_length=100)
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCarePlansId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_user_id: Union[int, float] = Field(...)
    clinician_user_id: Union[int, float] = Field(...)
    plan_summary: str = Field(..., max_length=100)
    goals: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPatientClinicianAssignmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_user_id: Union[int, float] = Field(...)
    clinician_user_id: Union[int, float] = Field(...)
    assigned_at_dt: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    consent_given: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutGeneticDataRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    provider: Optional[str]=None
    data_reference: str = Field(..., max_length=500)
    medication_sensitivities: Optional[str]=None
    linked_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostHealthProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    mental_health_score: Optional[Any]=None
    current_diagnoses: Optional[str]=None
    medications: Optional[str]=None
    wearable_device_id: Optional[str]=None
    genetic_data_linked: Union[int, float] = Field(...)
    last_assessment_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHealthProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    mental_health_score: Optional[Any]=None
    current_diagnoses: Optional[str]=None
    medications: Optional[str]=None
    wearable_device_id: Optional[str]=None
    genetic_data_linked: Union[int, float] = Field(...)
    last_assessment_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReferrals(BaseModel):
    patient_user_id: Union[int, float] = Field(...)
    referring_clinician_id: Union[int, float] = Field(...)
    referred_clinician_id: Union[int, float] = Field(...)
    reason: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReferralsId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_user_id: Union[int, float] = Field(...)
    referring_clinician_id: Union[int, float] = Field(...)
    referred_clinician_id: Union[int, float] = Field(...)
    reason: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTherapyProgramTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    therapy_program_id: Union[int, float] = Field(...)
    day_number: Union[int, float] = Field(...)
    task_title: str = Field(..., max_length=255)
    task_type: str = Field(..., max_length=30)
    content: str = Field(..., max_length=100)
    is_completed: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWearableDevices(BaseModel):
    user_id: Union[int, float] = Field(...)
    device_name: str = Field(..., max_length=100)
    device_model: Optional[str]=None
    integration_source: Optional[str]=None
    external_device_id: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    connected_at_dt: str = Field(..., max_length=100)
    last_sync_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWearableDevicesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    device_name: str = Field(..., max_length=100)
    device_model: Optional[str]=None
    integration_source: Optional[str]=None
    external_device_id: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    connected_at_dt: str = Field(..., max_length=100)
    last_sync_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTherapyProgramsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    program_type: str = Field(..., max_length=30)
    completion_percentage: Any = Field(...)
    current_day: Union[int, float] = Field(...)
    started_at_dt: Optional[str]=None
    last_activity_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetOutbreakAlertsIdQueryParams(BaseModel):
    """Query parameter validation for get_outbreak_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetClinicianProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_clinician_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMoodCheckinsIdQueryParams(BaseModel):
    """Query parameter validation for get_mood_checkins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCarePlansIdQueryParams(BaseModel):
    """Query parameter validation for get_care_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_session_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPatientClinicianAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_patient_clinician_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGeneticDataRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_genetic_data_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMentalHealthAssessmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_mental_health_assessments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAccessSubsidyProgramsIdQueryParams(BaseModel):
    """Query parameter validation for get_access_subsidy_programs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMentalHealthAssessmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mental_health_assessments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMoodCheckinsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mood_checkins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAccessSubsidyProgramsIdQueryParams(BaseModel):
    """Query parameter validation for delete_access_subsidy_programs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTherapyProgramTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_therapy_program_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOutbreakAlertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_outbreak_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPeerSupportGroupsIdQueryParams(BaseModel):
    """Query parameter validation for get_peer_support_groups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePeerSupportGroupsIdQueryParams(BaseModel):
    """Query parameter validation for delete_peer_support_groups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPeerGroupMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for get_peer_group_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePeerGroupMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_peer_group_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_session_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteClinicianProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_clinician_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBiometricReadingsIdQueryParams(BaseModel):
    """Query parameter validation for get_biometric_readings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPeerGroupMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_peer_group_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePeerGroupMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_peer_group_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetJournalEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_journal_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteJournalEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_journal_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHealthAlertsIdQueryParams(BaseModel):
    """Query parameter validation for get_health_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCarePlansIdQueryParams(BaseModel):
    """Query parameter validation for delete_care_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBiometricReadingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_biometric_readings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePatientClinicianAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_patient_clinician_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTherapyProgramsIdQueryParams(BaseModel):
    """Query parameter validation for get_therapy_programs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHealthAlertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_health_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGeneticDataRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_genetic_data_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHealthProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_health_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHealthProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_health_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReferralsIdQueryParams(BaseModel):
    """Query parameter validation for get_referrals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReferralsIdQueryParams(BaseModel):
    """Query parameter validation for delete_referrals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTherapyProgramTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_therapy_program_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWearableDevicesIdQueryParams(BaseModel):
    """Query parameter validation for get_wearable_devices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWearableDevicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_wearable_devices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTherapyProgramsIdQueryParams(BaseModel):
    """Query parameter validation for delete_therapy_programs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
