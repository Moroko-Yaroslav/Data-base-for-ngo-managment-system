from sqlalchemy import (
    String, Text, Date, DateTime, Integer, ForeignKey, ForeignKeyConstraint, Numeric, UniqueConstraint,
    CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint("end_date IS NULL OR start_date IS NULL OR end_date >= start_date", name="ck_project_dates"),
        CheckConstraint("budget IS NULL OR budget >= 0", name="ck_project_budget"),
    )
    project_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_name: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    start_date: Mapped[object | None] = mapped_column(Date)
    end_date: Mapped[object | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="planned")
    budget: Mapped[float | None] = mapped_column(Numeric(12, 2))
    project_members: Mapped[list["ProjectMember"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    project_veterans: Mapped[list["ProjectVeteran"]] = relationship(back_populates="project", cascade="all, delete-orphan")

class Member(Base):
    __tablename__ = "members"
    member_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    middle_name: Mapped[str | None] = mapped_column(String(100))
    position: Mapped[str | None] = mapped_column(String(150))
    login: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(30), nullable=False, default="viewer")
    email: Mapped[str | None] = mapped_column(String(255), unique=True)
    phone: Mapped[str | None] = mapped_column(String(30))
    joined_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
    project_members: Mapped[list["ProjectMember"]] = relationship(back_populates="member", cascade="all, delete-orphan")
    granted_permissions: Mapped[list["MemberPermission"]] = relationship(back_populates="member", cascade="all, delete-orphan")

class ProjectMember(Base):
    __tablename__ = "project_members"
    __table_args__ = (UniqueConstraint("project_id", "member_id", name="uq_project_member"),)
    project_member_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.member_id", ondelete="CASCADE"), nullable=False)
    participation_date: Mapped[object] = mapped_column(Date, nullable=False, server_default=func.current_date())
    project: Mapped[Project] = relationship(back_populates="project_members")
    member: Mapped[Member] = relationship(back_populates="project_members")

class Permission(Base):
    __tablename__ = "permissions"
    permission_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    permission_name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    granted_members: Mapped[list["MemberPermission"]] = relationship(back_populates="permission", cascade="all, delete-orphan")

class MemberPermission(Base):
    __tablename__ = "member_permissions"
    __table_args__ = (UniqueConstraint("member_id", "permission_id", name="uq_member_permission"),)
    member_permission_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.member_id", ondelete="CASCADE"), nullable=False)
    permission_id: Mapped[int] = mapped_column(ForeignKey("permissions.permission_id", ondelete="CASCADE"), nullable=False)
    granted_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
    member: Mapped[Member] = relationship(back_populates="granted_permissions")
    permission: Mapped[Permission] = relationship(back_populates="granted_members")

class Veteran(Base):
    __tablename__ = "veterans"
    veteran_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    middle_name: Mapped[str | None] = mapped_column(String(100))
    contact_info: Mapped[str | None] = mapped_column(Text)
    birth_date: Mapped[object | None] = mapped_column(Date)
    phone: Mapped[str | None] = mapped_column(String(30))
    address: Mapped[str | None] = mapped_column(Text)
    veteran_status: Mapped[str] = mapped_column(String(50), nullable=False, default="registered")
    project_veterans: Mapped[list["ProjectVeteran"]] = relationship(back_populates="veteran", cascade="all, delete-orphan")

class ProjectVeteran(Base):
    __tablename__ = "project_veterans"
    __table_args__ = (UniqueConstraint("project_id", "veteran_id", name="uq_project_veteran"),)
    project_veteran_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False)
    veteran_id: Mapped[int] = mapped_column(ForeignKey("veterans.veteran_id", ondelete="CASCADE"), nullable=False)
    enrolled_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
    inclusion_status: Mapped[str] = mapped_column(String(30), nullable=False, default="active")
    project: Mapped[Project] = relationship(back_populates="project_veterans")
    veteran: Mapped[Veteran] = relationship(back_populates="project_veterans")

class Assistance(Base):
    __tablename__ = "assistance"
    __table_args__ = (
        ForeignKeyConstraint(["project_id", "veteran_id"], ["project_veterans.project_id", "project_veterans.veteran_id"], ondelete="CASCADE", name="fk_assistance_project_veteran"),
        CheckConstraint("amount IS NULL OR amount >= 0", name="ck_assistance_amount"),
    )
    assistance_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(Integer, nullable=False)
    veteran_id: Mapped[int] = mapped_column(Integer, nullable=False)
    assistance_type: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    assistance_datetime: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
    provider_id: Mapped[int | None] = mapped_column(ForeignKey("members.member_id", ondelete="SET NULL"))
    notes: Mapped[str | None] = mapped_column(Text)
    amount: Mapped[float | None] = mapped_column(Numeric(12, 2))
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="provided")

# Provider is an optional member of the organization who delivered the assistance.
Assistance.provider = relationship(Member, foreign_keys=[Assistance.provider_id])
