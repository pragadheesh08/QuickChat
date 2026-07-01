import os
import shutil
from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse

from quickchat.api.v1.auth.router import get_current_user
from quickchat.api.v1.file.models import FileUploadRequest
from quickchat.api.v1.file.transfer import TransferManager
from quickchat.db.chat.service import get_conversation_obj

router = APIRouter(prefix="/v1/file")
transferManager = TransferManager()


@router.post(
    "/",
    responses={
        401: {"description": "Cannot use conversation"},
        404: {"description": "Conversation not found"},
    },
)
async def upload_file_req(
    req: FileUploadRequest,
    current_user=Depends(get_current_user),
):
    try:
        if req.version != 1.0:
            raise ValueError("invaid request")

        conversation = await get_conversation_obj(req.conv_id)

        if not conversation:
            raise HTTPException(status.HTTP_404_NOT_FOUND)

        if conversation.from_user != current_user.id:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED)

        url = await transferManager.create_upload_gateway(
            conversation,
            req.file_name,
        )

        return {
            "message": "ok",
            "url": url,
        }
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST)
    except IOError as e:
        print("error", e)
        raise HTTPException(status_code=status.HTTP_417_EXPECTATION_FAILED)


@router.post("/{url}")
async def upload_file(
    url: str,
    file: UploadFile = File(),
    current_user=Depends(get_current_user),
):
    try:
        gateway = transferManager.get_file_req(url)
        if gateway.from_uid != current_user.id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

        if gateway.expires <= datetime.now(timezone.utc):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    except KeyError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    with open(await transferManager.upload_file(gateway), "wb") as f:
        shutil.copyfileobj(file.file, f)


@router.get("/{url}")
async def download_file(
    url: str,
    background_tasks: BackgroundTasks,
    current_user=Depends(get_current_user),
):
    try:
        fname, path = await transferManager.download_url(current_user.id, url)
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST)

    background_tasks.add_task(os.remove, path)

    return FileResponse(
        path=path,
        filename=fname,
    )
