from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from app.schemas.response import APIResponse, ListResponse
from app.schemas.application import ApplicationCreate, ApplicationResponse, ApplicationUpdate, ApplicationStatistics
from sqlalchemy.orm import Session
from app.database import connect_db
from app.dependencies.auth import require_roles
from app.utils.constants import UserRole
from app.models.application import Application
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.utils.constants import ApplicationStatus, SortOrder, SortBy
from app.services.application_service import get_application_by_id, update_application_service, get_all_applications, get_application_statistics
from typing import Optional
from app.services.embedding_service import semantic_search
from app.services.vector_service import store_application_embedding, build_application_document, delete_application_embedding


router = APIRouter(
    prefix="/applications",
    tags=["Applications"],
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.USER))]
)

@router.get("/semantic-search", response_model=APIResponse)
def search_applications_semantically(
    query: str = Query(..., min_length=1),
    top_k: int = Query(default=3, ge=1, le=20),
    db: Session = Depends(connect_db),
    user: User = Depends(get_current_user)
):
    applications, total = get_all_applications(db, user.id)

    application_list = [
        {
            "id": item.id,
            "text": f"{item.company} {item.job_title} {item.notes or ''}".strip()
        }
        for item in applications
    ]

    results = semantic_search(query, application_list, top_k)

    application_map = {
        item.id: item for item in applications
    }

    data = [
        {
            "application": ApplicationResponse.model_validate(
                application_map[item["application_id"]]
            ),
            "similarity": item["similarity"]
        }
        for item in results
    ]

    return {
        "status": 200,
        "data": data,
        "message": "Semantic search successful"
    }



@router.get(
    "/statistics",
    response_model=APIResponse[ApplicationStatistics],
    status_code=200
)
def get_statistics(
    db: Session = Depends(connect_db),
    current_user: User = Depends(get_current_user)
):
    statistics = get_application_statistics(
        db, current_user.id
    )
    final_statistics = {}
    for status in ApplicationStatus:
     final_statistics[status.value] = statistics.get(status.value, 0)

    final_statistics["total"] = sum(final_statistics.values())


    return {
        "status": 200,
        "message": "Statistics fetched successfully",
        "data": final_statistics
    }


# Create Application
@router.post("/", response_model= APIResponse[ApplicationResponse], status_code= 201)
def create_application(data: ApplicationCreate , db: Session= Depends(connect_db), current_user: User = Depends(get_current_user)):
    existing_application = db.query(Application).filter(
    Application.user_id == current_user.id,
    Application.company == data.company,
    Application.job_title == data.job_title,
    Application.location == data.location
).first()
    if existing_application: 
       raise HTTPException(
        status_code=409,
        detail="Application already exists."
    )
 
    application = Application(
    user_id=current_user.id,
    **data.model_dump(mode="json")
)
    db.add(application)
    db.commit()
    db.refresh(application)
    try:
      vector_doc = build_application_document(application)
      store_application_embedding(application.id, current_user.id,vector_doc)

    except Exception:
       return {"status": 201, "message": "Application created successfully, but semantic indexing failed.", "data": application}
    
    return{"status": 201, "message": "Application added Successfully!!", "data": application}




# Get Application
@router.get("/", response_model= ListResponse[ApplicationResponse], status_code=200)
def get_applications(db: Session=Depends(connect_db),current_user: User = Depends(get_current_user), search: Optional[str] = None,   status: Optional[ApplicationStatus] = None,
    location: Optional[str] = None, sortOrder: SortOrder = SortOrder.DESC, sortBy: SortBy = SortBy.CREATED_AT, page: Optional[int]=1,pageSize: Optional[int]=100):
   applications, total = get_all_applications(db, current_user.id, search, status, location,sortOrder,sortBy,page,pageSize)
   return {"status": 200, "message":"here are your all reacords", "data":applications, "count": len(applications), "total": total}

# Get Application By ID
@router.get("/{id}", response_model= APIResponse[ApplicationResponse], status_code=200)
def get_application(id:int,db: Session=Depends(connect_db),current_user: User = Depends(get_current_user)):
   application = get_application_by_id(id,current_user.id,db)
   return {"status": 200, "message":"here are your all reacords", "data":application}

# Update Application
@router.put(
    "/{id}",
    response_model=APIResponse[ApplicationResponse],
    status_code=200
)
def update_application(
    id: int,
    data: ApplicationUpdate,
    db: Session = Depends(connect_db),
    current_user: User = Depends(get_current_user),
):
    application, document_changed = update_application_service(
        id, current_user.id, db, data
    )

    if document_changed:
        try:
            vector_doc = build_application_document(application)

            store_application_embedding(
                application.id,
                current_user.id,
                vector_doc
            )

        except Exception:
            return {
                "status": 200,
                "message": "Application updated successfully, but semantic indexing failed.",
                "data": application
            }

    return {
        "status": 200,
        "message": "Application updated successfully",
        "data": application
    }


# Update Status
@router.patch("/{id}", response_model=APIResponse[ApplicationResponse], status_code=200)    #need to move logic to service
def update_application(
    id: int,
    status: ApplicationStatus,
    db: Session = Depends(connect_db),
    current_user: User = Depends(get_current_user),
):
    application = (
        db.query(Application)
        .filter(Application.user_id == current_user.id, Application.id == id)
        .first()
    )

    if application is None:
        raise HTTPException(status_code=404, detail="No records found")
    application.status = status.value

    db.commit()
    db.refresh(application)

    return {
        "status": 200,
        "message": "Application updated successfully",
        "data": application,
    }


# Deleted Applications
@router.delete("/{id}", response_model=APIResponse[ApplicationResponse])       #need to move logic to service
def delete_application(id:int,db:Session=Depends(connect_db), current_user: User= Depends(get_current_user)):
    application = db.query(Application).filter(Application.user_id == current_user.id, Application.id == id).first()
    if application is None:
        raise HTTPException(status_code=404, detail="Application Not Found") 
    application_data = ApplicationResponse.model_validate(application)
    db.delete(application)
    db.commit()
    try:
       delete_application_embedding(id)
    except Exception:
            return {
                "status": 200,
                "message": "Application Deleted successfully, but Vector Deletion failed.",
                "data": application_data
            } 
    return {
        "status": 200,
        "message": "Application Deleted successfully",
        "data": application_data,
    }

    














