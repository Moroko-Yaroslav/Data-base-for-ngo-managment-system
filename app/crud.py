from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload
from . import models
from .auth import hash_password

def dashboard_stats(db: Session):
    return {
        "projects": db.scalar(select(func.count()).select_from(models.Project)) or 0,
        "members": db.scalar(select(func.count()).select_from(models.Member)) or 0,
        "veterans": db.scalar(select(func.count()).select_from(models.Veteran)) or 0,
        "assistance": db.scalar(select(func.count()).select_from(models.Assistance)) or 0,
    }

def list_projects(db): return db.scalars(select(models.Project).order_by(models.Project.project_id.desc())).all()
def list_veterans(db): return db.scalars(select(models.Veteran).order_by(models.Veteran.veteran_id.desc())).all()
def list_members(db): return db.scalars(select(models.Member).order_by(models.Member.member_id)).all()

def list_assistance(db: Session):
    return db.scalars(
        select(models.Assistance)
        .order_by(models.Assistance.assistance_id.desc())
    ).all()


def create_project(db, data):
    obj = models.Project(**data); db.add(obj); db.commit(); db.refresh(obj); return obj
def update_project(db, obj, data):
    for k, v in data.items(): setattr(obj, k, v)
    db.commit(); db.refresh(obj); return obj
def delete_project(db, obj): db.delete(obj); db.commit()
def create_veteran(db, data):
    obj = models.Veteran(**data); db.add(obj); db.commit(); db.refresh(obj); return obj
def update_veteran(db, obj, data):
    for k, v in data.items(): setattr(obj, k, v)
    db.commit(); db.refresh(obj); return obj
def delete_veteran(db, obj): db.delete(obj); db.commit()
def create_member(db, data):
    password = data.pop("password", None)
    data["password_hash"] = hash_password(password or "ChangeMe123!")
    obj = models.Member(**data); db.add(obj); db.commit(); db.refresh(obj); return obj
def create_assistance(db, data):
    obj = models.Assistance(**data); db.add(obj); db.commit(); db.refresh(obj); return obj
def create_permission(db, data):
    obj = models.Permission(**data); db.add(obj); db.commit(); db.refresh(obj); return obj

def list_project_assistance(db: Session, project_id: int):
    return db.scalars(
        select(models.Assistance)
        .where(models.Assistance.project_id == project_id)
        .order_by(models.Assistance.assistance_datetime.desc())
    ).all()


def delete_member(db, obj):
    db.delete(obj)
    db.commit()
