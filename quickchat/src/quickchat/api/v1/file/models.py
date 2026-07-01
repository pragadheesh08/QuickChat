from datetime import datetime

from pydantic import BaseModel


class FileUploadRequest(BaseModel):
    conv_id: str
    file_name: str
    version: float


class FileUploadGateway(BaseModel):
    to_uid: str
    from_uid: str
    conv_id: str

    filename: str
    expires: datetime


class FileDownloadLink(BaseModel):
    conv_id: str
    filename: str
    url: str
