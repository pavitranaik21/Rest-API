"""
main.py
FastAPI CRUD REST API with JWT authentication.

Run:
    python -m uvicorn main:app --reload

Swagger:
    http://127.0.0.1:8000/docs
"""

from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    status,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm

import database as db

from schemas import (
    UserRegister,
    Token,
    ItemCreate,
    ItemUpdate,
    ItemOut,
)

from auth import (
    create_access_token,
    get_current_user,
)


# ============================================================
# FASTAPI APP
# ============================================================

app = FastAPI(
    title="Items API",
    description=(
        "A CRUD REST API with JWT authentication, "
        "built for the REST API Development internship task."
    ),
    version="1.0.0",
)


# ============================================================
# GLOBAL VALIDATION ERROR
# ============================================================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Validation failed",
            "errors": exc.errors(),
        },
    )


# ============================================================
# AUTHENTICATION
# ============================================================

@app.post(
    "/auth/register",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    tags=["auth"],
)
def register(user: UserRegister):

    try:
        db.create_user(
            user.username,
            user.password,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    return {
        "message": f"User '{user.username}' registered successfully."
    }


# IMPORTANT:
# OAuth2PasswordRequestForm makes Swagger's
# "Authorize" button work correctly.

@app.post(
    "/auth/login",
    response_model=Token,
    tags=["auth"],
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):

    user = db.authenticate_user(
        form_data.username,
        form_data.password,
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )

    token = create_access_token(
        {
            "sub": user["username"]
        }
    )

    return Token(
        access_token=token,
        token_type="bearer",
    )


# ============================================================
# CREATE ITEM
# ============================================================

@app.post(
    "/items",
    response_model=ItemOut,
    status_code=status.HTTP_201_CREATED,
    tags=["items"],
)
def create_item(
    item: ItemCreate,
    current_user: dict = Depends(get_current_user),
):

    created = db.create_item(
        item.model_dump(),
        owner=current_user["username"],
    )

    return created


# ============================================================
# GET ALL ITEMS
# ============================================================

@app.get(
    "/items",
    response_model=list[ItemOut],
    tags=["items"],
)
def list_items(
    current_user: dict = Depends(get_current_user),
):

    return db.list_items()


# ============================================================
# GET ONE ITEM
# ============================================================

@app.get(
    "/items/{item_id}",
    response_model=ItemOut,
    tags=["items"],
)
def get_item(
    item_id: int,
    current_user: dict = Depends(get_current_user),
):

    item = db.get_item(item_id)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail=f"Item {item_id} not found",
        )

    return item


# ============================================================
# UPDATE ITEM
# ============================================================

@app.put(
    "/items/{item_id}",
    response_model=ItemOut,
    tags=["items"],
)
def update_item(
    item_id: int,
    item: ItemUpdate,
    current_user: dict = Depends(get_current_user),
):

    updated = db.update_item(
        item_id,
        item.model_dump(
            exclude_unset=True
        ),
    )

    if updated is None:
        raise HTTPException(
            status_code=404,
            detail=f"Item {item_id} not found",
        )

    return updated


# ============================================================
# DELETE ITEM
# ============================================================

@app.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["items"],
)
def delete_item(
    item_id: int,
    current_user: dict = Depends(get_current_user),
):

    if not db.delete_item(item_id):
        raise HTTPException(
            status_code=404,
            detail=f"Item {item_id} not found",
        )

    return None


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get(
    "/",
    tags=["health"],
)
def health_check():

    return {
        "status": "ok",
        "message": (
            "Items API is running. "
            "See /docs for interactive documentation."
        ),
    }