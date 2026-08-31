from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from loguru import logger
import sqlite3
# pyrefly: ignore [missing-import]
from backend.dependencies import get_db, require_admin
# pyrefly: ignore [missing-import]
from backend.src.services import client_service

router = APIRouter(prefix="/admin", tags=["Admin Operations"])


class ClientCreate(BaseModel):
    username: str = Field(..., min_length=1, description="Login username for the client")
    password: str = Field(..., min_length=1, description="Login password for the client")
    name: str = Field(..., min_length=1, description="Name of the client")
    email: str = Field(..., description="Client email address")
    imap_host: str = Field(..., description="IMAP server host (e.g. imap.gmail.com or outlook.office365.com)")
    imap_port: int = Field(993, description="IMAP server port (usually 993)")
    app_password: str = Field(..., description="Plaintext IMAP app password")
    mailbox: str = Field("INBOX", description="Default mailbox directory")


class ClientUpdate(BaseModel):
    username: Optional[str] = Field(None, description="Updated username")
    password: Optional[str] = Field(None, description="Updated user login password")
    name: Optional[str] = Field(None, description="Updated client name")
    email: Optional[str] = Field(None, description="Updated client email")
    imap_host: Optional[str] = Field(None, description="Updated IMAP server host")
    imap_port: Optional[int] = Field(None, description="Updated IMAP server port")
    app_password: Optional[str] = Field(None, description="Updated plaintext IMAP app password")
    mailbox: Optional[str] = Field(None, description="Updated default mailbox")
    is_active: Optional[int] = Field(None, description="Updated active status (1 for active, 0 for inactive)")


@router.post("/clients", status_code=status.HTTP_201_CREATED)
def create_client(
    client_data: ClientCreate,
    db: sqlite3.Connection = Depends(get_db),
    admin_user: dict = Depends(require_admin)
):
    """
    Super Admin only endpoint to register a new client and configure their IMAP settings.
    """
    logger.info(
        f"Admin '{admin_user['username']}' requested client registration for: "
        f"username='{client_data.username}', email='{client_data.email}'"
    )
    try:
        client_id = client_service.add_client(
            db,
            username=client_data.username,
            password=client_data.password,
            name=client_data.name,
            email=client_data.email,
            imap_host=client_data.imap_host,
            app_password=client_data.app_password,
            imap_port=client_data.imap_port,
            mailbox=client_data.mailbox
        )
        logger.info(f"Successfully registered client '{client_data.username}' with ID {client_id}")
        return {
            "message": "Client created successfully",
            "client_id": client_id,
            "username": client_data.username,
            "email": client_data.email
        }
    except ValueError as e:
        logger.warning(f"Validation failure during client creation by '{admin_user['username']}': {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected system error during client creation by '{admin_user['username']}': {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database or system error: {str(e)}"
        )


@router.get("/clients")
def list_clients(
    db: sqlite3.Connection = Depends(get_db),
    admin_user: dict = Depends(require_admin)
):
    """
    Super Admin only endpoint to list all registered clients.
    """
    try:
        raw_clients = client_service.get_clients(db)
        clients = [dict(row) for row in raw_clients]
        return clients
    except Exception as e:
        logger.error(f"Error fetching client list: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database or system error: {str(e)}"
        )


@router.get("/clients/{client_id}")
def get_client(
    client_id: int,
    db: sqlite3.Connection = Depends(get_db),
    admin_user: dict = Depends(require_admin)
):
    """
    Super Admin only endpoint to fetch specific client profile details.
    """
    client = client_service.get_client_details_by_id(db, client_id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Client with ID {client_id} not found"
        )
    res = dict(client)
    if "app_password" in res:
        res["app_password_configured"] = bool(res["app_password"])
        del res["app_password"]
    return res


@router.put("/clients/{client_id}")
def update_client(
    client_id: int,
    client_data: ClientUpdate,
    db: sqlite3.Connection = Depends(get_db),
    admin_user: dict = Depends(require_admin)
):
    """
    Super Admin only endpoint to update client profile or login credentials.
    """
    update_kwargs = {k: v for k, v in client_data.model_dump().items() if v is not None}
    if not update_kwargs:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update"
        )
    try:
        client_service.update_client_profile(db, client_id, **update_kwargs)
        logger.info(f"Admin '{admin_user['username']}' updated client ID {client_id}")
        return {"message": "Client updated successfully", "client_id": client_id}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error updating client ID {client_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )


@router.delete("/clients/{client_id}")
def delete_client(
    client_id: int,
    db: sqlite3.Connection = Depends(get_db),
    admin_user: dict = Depends(require_admin)
):
    """
    Super Admin only endpoint to delete a client and their associated login user account.
    """
    try:
        client_service.delete_client_profile(db, client_id)
        logger.info(f"Admin '{admin_user['username']}' deleted client ID {client_id}")
        return {"message": "Client deleted successfully", "client_id": client_id}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error deleting client ID {client_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
