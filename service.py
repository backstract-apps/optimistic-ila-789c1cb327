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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_cleaner_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.CleanerProfiles)

    cleaner_profiles_all = query.all()
    cleaner_profiles_all = (
        [new_data.to_dict() for new_data in cleaner_profiles_all]
        if cleaner_profiles_all
        else cleaner_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cleaner_profiles_all": cleaner_profiles_all},
    }
    return res


async def get_cleaner_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CleanerProfiles)
    query = query.filter(and_(models.CleanerProfiles.id == id))

    cleaner_profiles_one = query.first()

    cleaner_profiles_one = (
        (
            cleaner_profiles_one.to_dict()
            if hasattr(cleaner_profiles_one, "to_dict")
            else vars(cleaner_profiles_one)
        )
        if cleaner_profiles_one
        else cleaner_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cleaner_profiles_one": cleaner_profiles_one},
    }
    return res


async def post_cleaner_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostCleanerProfiles,
):
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    assigned_zone: str = raw_data.assigned_zone
    employment_type: str = raw_data.employment_type
    performance_score: float = raw_data.performance_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "full_name": full_name,
        "phone_number": phone_number,
        "assigned_zone": assigned_zone,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "employment_type": employment_type,
        "performance_score": performance_score,
    }
    new_cleaner_profiles = models.CleanerProfiles(**record_to_be_added)
    db.add(new_cleaner_profiles)
    db.commit()
    db.refresh(new_cleaner_profiles)
    cleaner_profiles_inserted_record = new_cleaner_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cleaner_profiles_inserted_record": cleaner_profiles_inserted_record},
    }
    return res


async def put_cleaner_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCleanerProfilesId,
):
    id: str = raw_data.id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    assigned_zone: str = raw_data.assigned_zone
    employment_type: str = raw_data.employment_type
    performance_score: float = raw_data.performance_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CleanerProfiles)
    query = query.filter(and_(models.CleanerProfiles.id == id))
    cleaner_profiles_edited_record = query.first()

    if cleaner_profiles_edited_record:
        for key, value in {
            "id": id,
            "full_name": full_name,
            "phone_number": phone_number,
            "assigned_zone": assigned_zone,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "employment_type": employment_type,
            "performance_score": performance_score,
        }.items():
            setattr(cleaner_profiles_edited_record, key, value)

        db.commit()

        db.refresh(cleaner_profiles_edited_record)

        cleaner_profiles_edited_record = (
            cleaner_profiles_edited_record.to_dict()
            if hasattr(cleaner_profiles_edited_record, "to_dict")
            else vars(cleaner_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cleaner_profiles_edited_record": cleaner_profiles_edited_record},
    }
    return res


async def delete_cleaner_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CleanerProfiles)
    query = query.filter(and_(models.CleanerProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cleaner_profiles_deleted = record_to_delete.to_dict()
    else:
        cleaner_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cleaner_profiles_deleted": cleaner_profiles_deleted},
    }
    return res


async def get_subscription_plans(
    request: Request,
    db: Session,
):

    query = db.query(models.SubscriptionPlans)

    subscription_plans_all = query.all()
    subscription_plans_all = (
        [new_data.to_dict() for new_data in subscription_plans_all]
        if subscription_plans_all
        else subscription_plans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_all": subscription_plans_all},
    }
    return res


async def get_subscription_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))

    subscription_plans_one = query.first()

    subscription_plans_one = (
        (
            subscription_plans_one.to_dict()
            if hasattr(subscription_plans_one, "to_dict")
            else vars(subscription_plans_one)
        )
        if subscription_plans_one
        else subscription_plans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_one": subscription_plans_one},
    }
    return res


async def get_vehicles(
    request: Request,
    db: Session,
):

    query = db.query(models.Vehicles)

    vehicles_all = query.all()
    vehicles_all = (
        [new_data.to_dict() for new_data in vehicles_all]
        if vehicles_all
        else vehicles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_all": vehicles_all},
    }
    return res


async def post_subscription_plans(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptionPlans,
):
    plan_name: str = raw_data.plan_name
    vehicle_type: str = raw_data.vehicle_type
    monthly_price: float = raw_data.monthly_price
    daily_service_included: Union[int, float] = raw_data.daily_service_included
    washes_per_month: Union[int, float] = raw_data.washes_per_month
    interior_cleaning: Union[int, float] = raw_data.interior_cleaning
    add_ons: str = raw_data.add_ons
    is_combo: Union[int, float] = raw_data.is_combo
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "add_ons": add_ons,
        "is_combo": is_combo,
        "plan_name": plan_name,
        "vehicle_type": vehicle_type,
        "created_at_dt": created_at_dt,
        "monthly_price": monthly_price,
        "washes_per_month": washes_per_month,
        "interior_cleaning": interior_cleaning,
        "daily_service_included": daily_service_included,
    }
    new_subscription_plans = models.SubscriptionPlans(**record_to_be_added)
    db.add(new_subscription_plans)
    db.commit()
    db.refresh(new_subscription_plans)
    subscription_plans_inserted_record = new_subscription_plans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "subscription_plans_inserted_record": subscription_plans_inserted_record
        },
    }
    return res


async def put_subscription_plans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionPlansId,
):
    id: str = raw_data.id
    plan_name: str = raw_data.plan_name
    vehicle_type: str = raw_data.vehicle_type
    monthly_price: float = raw_data.monthly_price
    daily_service_included: Union[int, float] = raw_data.daily_service_included
    washes_per_month: Union[int, float] = raw_data.washes_per_month
    interior_cleaning: Union[int, float] = raw_data.interior_cleaning
    add_ons: str = raw_data.add_ons
    is_combo: Union[int, float] = raw_data.is_combo
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))
    subscription_plans_edited_record = query.first()

    if subscription_plans_edited_record:
        for key, value in {
            "id": id,
            "add_ons": add_ons,
            "is_combo": is_combo,
            "plan_name": plan_name,
            "vehicle_type": vehicle_type,
            "created_at_dt": created_at_dt,
            "monthly_price": monthly_price,
            "washes_per_month": washes_per_month,
            "interior_cleaning": interior_cleaning,
            "daily_service_included": daily_service_included,
        }.items():
            setattr(subscription_plans_edited_record, key, value)

        db.commit()

        db.refresh(subscription_plans_edited_record)

        subscription_plans_edited_record = (
            subscription_plans_edited_record.to_dict()
            if hasattr(subscription_plans_edited_record, "to_dict")
            else vars(subscription_plans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_edited_record": subscription_plans_edited_record},
    }
    return res


async def delete_subscription_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscription_plans_deleted = record_to_delete.to_dict()
    else:
        subscription_plans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_deleted": subscription_plans_deleted},
    }
    return res


async def get_service_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.ServiceLogs)

    service_logs_all = query.all()
    service_logs_all = (
        [new_data.to_dict() for new_data in service_logs_all]
        if service_logs_all
        else service_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_logs_all": service_logs_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJuaWtoaWxrdW1hcmJoaW1hdmFyYXB1QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImMwMGZjZDZmNmZjOTRiZWU4ZjhjYzA0M2YxNmFiYmM4IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIkIuTklLSElMS1VNQVIiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODM5MTE0MDUsICJleHBpcnlfdGltZSI6IDE3ODM5MTE0MDV9Qp9AR8KxB1XZjvDdd0juU60kVsnLtuebK3SxMxPq74SQX141Avm2lQp6prIBJFKANrGEsnDBXbZLjALFAyNbAQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_420e87b3cd8841a19471f96f39ad8ed3",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_service_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceLogs)
    query = query.filter(and_(models.ServiceLogs.id == id))

    service_logs_one = query.first()

    service_logs_one = (
        (
            service_logs_one.to_dict()
            if hasattr(service_logs_one, "to_dict")
            else vars(service_logs_one)
        )
        if service_logs_one
        else service_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_logs_one": service_logs_one},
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


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_payments(
    request: Request,
    db: Session,
):

    query = db.query(models.Payments)

    payments_all = query.all()
    payments_all = (
        [new_data.to_dict() for new_data in payments_all]
        if payments_all
        else payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_all": payments_all},
    }
    return res


async def post_service_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostServiceLogs,
):
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    cleaner_profile_id: Union[int, float] = raw_data.cleaner_profile_id
    status: str = raw_data.status
    service_date_dt: str = convert_to_datetime(raw_data.service_date_dt)
    before_photo_url: str = raw_data.before_photo_url
    after_photo_url: str = raw_data.after_photo_url
    customer_rating: Union[int, float] = raw_data.customer_rating
    customer_comment: str = raw_data.customer_comment
    check_in_dt: str = convert_to_datetime(raw_data.check_in_dt)
    check_out_dt: str = convert_to_datetime(raw_data.check_out_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "vehicle_id": vehicle_id,
        "check_in_dt": check_in_dt,
        "check_out_dt": check_out_dt,
        "created_at_dt": created_at_dt,
        "after_photo_url": after_photo_url,
        "customer_rating": customer_rating,
        "service_date_dt": service_date_dt,
        "before_photo_url": before_photo_url,
        "customer_comment": customer_comment,
        "cleaner_profile_id": cleaner_profile_id,
    }
    new_service_logs = models.ServiceLogs(**record_to_be_added)
    db.add(new_service_logs)
    db.commit()
    db.refresh(new_service_logs)
    service_logs_inserted_record = new_service_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_logs_inserted_record": service_logs_inserted_record},
    }
    return res


async def get_vehicles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))

    vehicles_one = query.first()

    vehicles_one = (
        (
            vehicles_one.to_dict()
            if hasattr(vehicles_one, "to_dict")
            else vars(vehicles_one)
        )
        if vehicles_one
        else vehicles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_one": vehicles_one},
    }
    return res


async def post_vehicles(
    request: Request,
    db: Session,
    raw_data: schemas.PostVehicles,
):
    user_id: Union[int, float] = raw_data.user_id
    subscription_plan_id: Union[int, float] = raw_data.subscription_plan_id
    vehicle_type: str = raw_data.vehicle_type
    make: str = raw_data.make
    model: str = raw_data.model
    color: str = raw_data.color
    parking_location: str = raw_data.parking_location
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "make": make,
        "color": color,
        "model": model,
        "user_id": user_id,
        "vehicle_type": vehicle_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "parking_location": parking_location,
        "subscription_plan_id": subscription_plan_id,
    }
    new_vehicles = models.Vehicles(**record_to_be_added)
    db.add(new_vehicles)
    db.commit()
    db.refresh(new_vehicles)
    vehicles_inserted_record = new_vehicles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_inserted_record": vehicles_inserted_record},
    }
    return res


async def put_vehicles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVehiclesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    subscription_plan_id: Union[int, float] = raw_data.subscription_plan_id
    vehicle_type: str = raw_data.vehicle_type
    make: str = raw_data.make
    model: str = raw_data.model
    color: str = raw_data.color
    parking_location: str = raw_data.parking_location
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))
    vehicles_edited_record = query.first()

    if vehicles_edited_record:
        for key, value in {
            "id": id,
            "make": make,
            "color": color,
            "model": model,
            "user_id": user_id,
            "vehicle_type": vehicle_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "parking_location": parking_location,
            "subscription_plan_id": subscription_plan_id,
        }.items():
            setattr(vehicles_edited_record, key, value)

        db.commit()

        db.refresh(vehicles_edited_record)

        vehicles_edited_record = (
            vehicles_edited_record.to_dict()
            if hasattr(vehicles_edited_record, "to_dict")
            else vars(vehicles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_edited_record": vehicles_edited_record},
    }
    return res


async def delete_vehicles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        vehicles_deleted = record_to_delete.to_dict()
    else:
        vehicles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_deleted": vehicles_deleted},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    address_line: str = raw_data.address_line
    society_name: str = raw_data.society_name
    referral_code: str = raw_data.referral_code
    loyalty_credits: Union[int, float] = raw_data.loyalty_credits
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "full_name": full_name,
        "address_line": address_line,
        "phone_number": phone_number,
        "society_name": society_name,
        "created_at_dt": created_at_dt,
        "referral_code": referral_code,
        "updated_at_dt": updated_at_dt,
        "loyalty_credits": loyalty_credits,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    address_line: str = raw_data.address_line
    society_name: str = raw_data.society_name
    referral_code: str = raw_data.referral_code
    loyalty_credits: Union[int, float] = raw_data.loyalty_credits
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "full_name": full_name,
            "address_line": address_line,
            "phone_number": phone_number,
            "society_name": society_name,
            "created_at_dt": created_at_dt,
            "referral_code": referral_code,
            "updated_at_dt": updated_at_dt,
            "loyalty_credits": loyalty_credits,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """fVot9UAQ9wb6mCWjNB43vMoSr_e_a1te7Cnjao94UfY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    payments_one = query.first()

    payments_one = (
        (
            payments_one.to_dict()
            if hasattr(payments_one, "to_dict")
            else vars(payments_one)
        )
        if payments_one
        else payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_one": payments_one},
    }
    return res


async def post_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPayments,
):
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    plan_name: str = raw_data.plan_name
    billing_month: str = raw_data.billing_month
    payment_method: str = raw_data.payment_method
    status: str = raw_data.status
    invoice_url: str = raw_data.invoice_url
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "status": status,
        "user_id": user_id,
        "plan_name": plan_name,
        "paid_at_dt": paid_at_dt,
        "invoice_url": invoice_url,
        "billing_month": billing_month,
        "created_at_dt": created_at_dt,
        "payment_method": payment_method,
    }
    new_payments = models.Payments(**record_to_be_added)
    db.add(new_payments)
    db.commit()
    db.refresh(new_payments)
    payments_inserted_record = new_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_inserted_record": payments_inserted_record},
    }
    return res


async def put_payments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    plan_name: str = raw_data.plan_name
    billing_month: str = raw_data.billing_month
    payment_method: str = raw_data.payment_method
    status: str = raw_data.status
    invoice_url: str = raw_data.invoice_url
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))
    payments_edited_record = query.first()

    if payments_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "status": status,
            "user_id": user_id,
            "plan_name": plan_name,
            "paid_at_dt": paid_at_dt,
            "invoice_url": invoice_url,
            "billing_month": billing_month,
            "created_at_dt": created_at_dt,
            "payment_method": payment_method,
        }.items():
            setattr(payments_edited_record, key, value)

        db.commit()

        db.refresh(payments_edited_record)

        payments_edited_record = (
            payments_edited_record.to_dict()
            if hasattr(payments_edited_record, "to_dict")
            else vars(payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_edited_record": payments_edited_record},
    }
    return res


async def delete_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payments_deleted = record_to_delete.to_dict()
    else:
        payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_deleted": payments_deleted},
    }
    return res


async def put_service_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServiceLogsId,
):
    id: str = raw_data.id
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    cleaner_profile_id: Union[int, float] = raw_data.cleaner_profile_id
    status: str = raw_data.status
    service_date_dt: str = convert_to_datetime(raw_data.service_date_dt)
    before_photo_url: str = raw_data.before_photo_url
    after_photo_url: str = raw_data.after_photo_url
    customer_rating: Union[int, float] = raw_data.customer_rating
    customer_comment: str = raw_data.customer_comment
    check_in_dt: str = convert_to_datetime(raw_data.check_in_dt)
    check_out_dt: str = convert_to_datetime(raw_data.check_out_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ServiceLogs)
    query = query.filter(and_(models.ServiceLogs.id == id))
    service_logs_edited_record = query.first()

    if service_logs_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "vehicle_id": vehicle_id,
            "check_in_dt": check_in_dt,
            "check_out_dt": check_out_dt,
            "created_at_dt": created_at_dt,
            "after_photo_url": after_photo_url,
            "customer_rating": customer_rating,
            "service_date_dt": service_date_dt,
            "before_photo_url": before_photo_url,
            "customer_comment": customer_comment,
            "cleaner_profile_id": cleaner_profile_id,
        }.items():
            setattr(service_logs_edited_record, key, value)

        db.commit()

        db.refresh(service_logs_edited_record)

        service_logs_edited_record = (
            service_logs_edited_record.to_dict()
            if hasattr(service_logs_edited_record, "to_dict")
            else vars(service_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_logs_edited_record": service_logs_edited_record},
    }
    return res


async def delete_service_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceLogs)
    query = query.filter(and_(models.ServiceLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_logs_deleted = record_to_delete.to_dict()
    else:
        service_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_logs_deleted": service_logs_deleted},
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


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """fVot9UAQ9wb6mCWjNB43vMoSr_e_a1te7Cnjao94UfY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """fVot9UAQ9wb6mCWjNB43vMoSr_e_a1te7Cnjao94UfY=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
