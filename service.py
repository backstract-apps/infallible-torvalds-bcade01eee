from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    from fastapi import HTTPException

    # ISO format with timezone handling
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            pass
    # supported datetime formats
    formats_to_try = [
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S.%f",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%d-%m-%YT%H:%M:%S",
        "%d-%m-%Y %H:%M:%S",
        "%d-%m-%Y",
    ]
    for fmt in formats_to_try:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue

    raise HTTPException(
        status_code=422,
        detail=f"Improper format in datetime: {date_string}. Expected formats: ISO 8601, YYYY-MM-DD [HH:MM:SS[.ffffff]], or DD-MM-YYYY [HH:MM:SS]",
    )


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: Union[int, float] = raw_data.id
    match_id: Union[int, float] = raw_data.match_id
    sender_id: Union[int, float] = raw_data.sender_id
    content: str = raw_data.content
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "is_read": is_read,
            "match_id": match_id,
            "sender_id": sender_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        # db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def get_messages_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def get_matches(request: Request, db: Session):

    query = db.query(models.Matches)

    matches_all = query.all()
    matches_all = (
        [new_data.to_dict() for new_data in matches_all] if matches_all else matches_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_all": matches_all},
    }
    return res


async def get_profiles(request: Request, db: Session):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_messages(request: Request, db: Session):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def get_users(request: Request, db: Session):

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


async def put_matches_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMatchesId,
):
    id: Union[int, float] = raw_data.id
    user1_id: Union[int, float] = raw_data.user1_id
    user2_id: Union[int, float] = raw_data.user2_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Matches)
    query = query.filter(and_(models.Matches.id == id))
    matches_edited_record = query.first()

    if matches_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user1_id": user1_id,
            "user2_id": user2_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(matches_edited_record, key, value)

        db.commit()

        # db.refresh(matches_edited_record)

        matches_edited_record = (
            matches_edited_record.to_dict()
            if hasattr(matches_edited_record, "to_dict")
            else vars(matches_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_edited_record": matches_edited_record},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    match_id: Union[int, float] = raw_data.match_id
    sender_id: Union[int, float] = raw_data.sender_id
    content: str = raw_data.content
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "is_read": is_read,
        "match_id": match_id,
        "sender_id": sender_id,
        "created_at_dt": created_at_dt,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    # db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def get_profiles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    first_name: str = raw_data.first_name
    date_of_birth_dt: datetime.date = convert_to_datetime(raw_data.date_of_birth_dt)
    location_city: str = raw_data.location_city
    relationship_goal: str = raw_data.relationship_goal

    record_to_be_added = {
        "user_id": user_id,
        "first_name": first_name,
        "location_city": location_city,
        "date_of_birth_dt": date_of_birth_dt,
        "relationship_goal": relationship_goal,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    # db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    first_name: str = raw_data.first_name
    date_of_birth_dt: datetime.date = convert_to_datetime(raw_data.date_of_birth_dt)
    location_city: str = raw_data.location_city
    relationship_goal: str = raw_data.relationship_goal

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "first_name": first_name,
            "location_city": location_city,
            "date_of_birth_dt": date_of_birth_dt,
            "relationship_goal": relationship_goal,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        # db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def post_matches(
    request: Request,
    db: Session,
    raw_data: schemas.PostMatches,
):
    user1_id: Union[int, float] = raw_data.user1_id
    user2_id: Union[int, float] = raw_data.user2_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user1_id": user1_id,
        "user2_id": user2_id,
        "created_at_dt": created_at_dt,
    }
    new_matches = models.Matches(**record_to_be_added)
    db.add(new_matches)
    db.commit()
    # db.refresh(new_matches)
    matches_inserted_record = new_matches.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_inserted_record": matches_inserted_record},
    }
    return res


async def delete_matches_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Matches)
    query = query.filter(and_(models.Matches.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        matches_deleted = record_to_delete.to_dict()
    else:
        matches_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_deleted": matches_deleted},
    }
    return res


async def delete_messages_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def get_matches_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Matches)
    query = query.filter(and_(models.Matches.id == id))

    matches_one = query.first()

    matches_one = (
        (
            matches_one.to_dict()
            if hasattr(matches_one, "to_dict")
            else vars(matches_one)
        )
        if matches_one
        else matches_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_one": matches_one},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password_hash: str = raw_data.password_hash
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
            "password_hash": password_hash,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        # db.refresh(users_edited_record)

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


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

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


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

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
    password_hash: str = raw_data.password_hash
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
        "password_hash": password_hash,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res
