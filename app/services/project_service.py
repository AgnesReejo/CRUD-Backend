from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.project import Project, StatusEnum, STATUS_TRANSITIONS
from app.models.user import User, RoleEnum
from app.schemas.project import ProjectCreate, ProjectUpdate


# ─── Helpers ──────────────────────────────────────────────────────────────────

def get_project_or_404(db: Session, project_id: int) -> Project:
    """Fetch a project by id or raise 404"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    return project


def check_read_permission(project: Project, current_user: User):
    """
    Admins and managers can read any project.
    Users can only read their own projects.
    """
    if current_user.role == RoleEnum.user and project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view this project"
        )


def check_update_permission(project: Project, current_user: User):
    """
    Admins and managers can update any project.
    Users can only update their own projects.
    """
    if current_user.role == RoleEnum.user and project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this project"
        )


def validate_status_transition(current_status: StatusEnum, new_status: StatusEnum):
    """
    Checks if the status transition is allowed.
    Raises 400 if the transition is invalid.
    """
    allowed = STATUS_TRANSITIONS.get(current_status, [])
    if new_status not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status transition: '{current_status}' → '{new_status}'"
        )


# ─── CRUD Operations ──────────────────────────────────────────────────────────

def get_all_projects(db: Session, current_user: User) -> list[Project]:
    """
    Admins and managers see all projects.
    Users see only their own projects.
    """
    if current_user.role in [RoleEnum.admin, RoleEnum.manager]:
        return db.query(Project).all()

    return db.query(Project).filter(Project.owner_id == current_user.id).all()


def get_project_by_id(db: Session, project_id: int, current_user: User) -> Project:
    """Get a single project — enforces read permission for users"""
    project = get_project_or_404(db, project_id)
    check_read_permission(project, current_user)
    return project


def create_project(db: Session, data: ProjectCreate, current_user: User) -> Project:
    """
    Any role can create a project.
    Owner is always set from the JWT — never from request body.
    """
    new_project = Project(
        title=data.title,
        description=data.description,
        owner_id=current_user.id,
        status=StatusEnum.draft  # Always starts as draft
    )

    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    return new_project


def update_project(
    db: Session,
    project_id: int,
    data: ProjectUpdate,
    current_user: User
) -> Project:
    """
    Updates a project.
    - Enforces update permission based on role
    - Validates status transitions if status is being changed
    """
    project = get_project_or_404(db, project_id)
    check_update_permission(project, current_user)

    # Only update fields that were actually sent in the request
    if data.title is not None:
        project.title = data.title

    if data.description is not None:
        project.description = data.description

    if data.status is not None:
        validate_status_transition(project.status, data.status)
        project.status = data.status

    db.commit()
    db.refresh(project)

    return project


def delete_project(db: Session, project_id: int, current_user: User):
    """
    Deletes a project. Admin only.
    The role check is already enforced at the router level,
    but we double-check here for safety.
    """
    if current_user.role != RoleEnum.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can delete projects"
        )

    project = get_project_or_404(db, project_id)

    db.delete(project)
    db.commit()