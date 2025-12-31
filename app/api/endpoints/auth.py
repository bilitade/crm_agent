"""
API Key Management endpoints
Allows creating, listing, updating, and deleting API keys
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.services.auth_service import AuthService
from app.models.schemas import (
    APIKeyCreate, APIKeyResponse, APIKeyList, APIKeyUpdate, MessageResponse
)
from app.middleware.auth import get_api_key_dependency

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Dependency for API key validation (only for management endpoints)
require_api_key = get_api_key_dependency()


@router.post("/keys", response_model=APIKeyResponse, name="create_api_key")
async def create_api_key(
    key_data: APIKeyCreate,
    db: Session = Depends(get_db),
    _: str = Depends(require_api_key)
):
    """
    Create a new API key for accessing the TAS microservice

    **Security Note**: The actual API key will only be shown once upon creation.
    Make sure to save it securely as it cannot be retrieved later.

    - **name**: Descriptive name for the API key
    - **description**: Optional description of the key's purpose
    - **is_active**: Whether the key should be active immediately (default: true)
    """
    try:
        auth_service = AuthService(db)
        return auth_service.create_api_key(key_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/keys", response_model=List[APIKeyList], name="list_api_keys")
async def list_api_keys(
    db: Session = Depends(get_db),
    _: str = Depends(require_api_key)
):
    """
    List all API keys (without showing the actual key values)

    Returns metadata about each API key including usage statistics.
    """
    try:
        auth_service = AuthService(db)
        return auth_service.list_api_keys()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/keys/{key_id}", response_model=APIKeyList, name="get_api_key")
async def get_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(require_api_key)
):
    """
    Get details of a specific API key

    - **key_id**: The ID of the API key to retrieve
    """
    try:
        auth_service = AuthService(db)
        api_key = auth_service.get_api_key(key_id)
        if not api_key:
            raise HTTPException(status_code=404, detail=f"API key {key_id} not found")
        return api_key
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/keys/{key_id}", response_model=APIKeyList, name="update_api_key")
async def update_api_key(
    key_id: int,
    update_data: APIKeyUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(require_api_key)
):
    """
    Update an API key's metadata

    - **key_id**: The ID of the API key to update
    - **name**: New name for the API key (optional)
    - **description**: New description (optional)
    - **is_active**: Activate or deactivate the key (optional)
    """
    try:
        auth_service = AuthService(db)
        updated_key = auth_service.update_api_key(key_id, update_data)
        if not updated_key:
            raise HTTPException(status_code=404, detail=f"API key {key_id} not found")
        return updated_key
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/keys/{key_id}", response_model=MessageResponse, name="delete_api_key")
async def delete_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(require_api_key)
):
    """
    Delete an API key

    **Warning**: This action cannot be undone. The API key will be permanently removed
    and any applications using it will lose access.

    - **key_id**: The ID of the API key to delete
    """
    try:
        auth_service = AuthService(db)
        if not auth_service.delete_api_key(key_id):
            raise HTTPException(status_code=404, detail=f"API key {key_id} not found")

        return MessageResponse(
            message=f"API key {key_id} has been successfully deleted",
            status="success"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", name="api_key_stats")
async def get_api_key_stats(
    db: Session = Depends(get_db),
    _: str = Depends(require_api_key)
):
    """
    Get API key usage statistics

    Returns aggregate statistics about API key usage across the system.
    """
    try:
        auth_service = AuthService(db)
        return auth_service.get_api_key_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
