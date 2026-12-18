from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.application import Application
from app.schemas.application import ApplicationUpdate
from typing import Optional
from sqlalchemy import or_, func
from app.utils.constants import ApplicationStatus,SortOrder,SortBy
from app.services.vector_service import build_application_document

     
def get_application_by_id(
    application_id: int,
    user_id: int,
    db: Session
):
    application = (
        db.query(Application)
        .filter(Application.user_id == user_id , Application.id == application_id).first()
    )
    if application is None:
          raise HTTPException(status_code=404, detail="No Records found")
    return application


# Update Application
def update_application_service(
    id: int,
    user_id: int,
    db: Session,
    data: ApplicationUpdate
):
    # 1. Fetch existing application
    application = get_application_by_id(id, user_id, db)

    # 2. Generate document before updating
    old_document = build_application_document(application)

    # 3. Update application fields
    updated_data = data.model_dump(
        exclude_unset=True,
        mode="json"
    )

    for key, value in updated_data.items():
        setattr(application, key, value)

    # 4. Save changes in SQLite
    db.commit()
    db.refresh(application)

    # 5. Generate document after updating
    new_document = build_application_document(application)

    # 6. Check whether searchable content changed
    document_changed = old_document != new_document

    return application, document_changed

def get_all_applications(
    db: Session,
    user_id: int,
    search: Optional[str] = None,
    status: Optional[ApplicationStatus] = None,
    location: Optional[str] = None,
    sortOrder: SortOrder = SortOrder.DESC,
    sortBy: SortBy = SortBy.CREATED_AT,
    page: Optional[int]=1,
    pageSize: Optional[int]=100
):
    query = db.query(Application).filter(
        Application.user_id == user_id
    )

    if search:
        query = query.filter(
            or_(
                Application.company.ilike(f"%{search}%"),
                Application.job_title.ilike(f"%{search}%"),
            )
        )
    if status:
        query = query.filter(Application.status == status.value)

    if location:
         query = query.filter(func.lower(Application.location) == location.lower())

    column = getattr(Application, sortBy.value)  
    query = query.order_by(
    column.asc() if sortOrder == SortOrder.ASC else column.desc(),
    Application.id.desc())
    total = query.count()

    offset = (page - 1) * pageSize      
    application =  query.limit(pageSize).offset(offset).all()   
    return application, total

def get_application_statistics(db, user_id):
    result = (
    db.query(
        Application.status,
        func.count(Application.id)
    )
    .filter(Application.user_id == user_id)
    .group_by(Application.status)
    .all()
)
    return dict(result)

     
