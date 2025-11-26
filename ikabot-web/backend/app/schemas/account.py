from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class IkariamAccountBase(BaseModel):
    account_name: str
    email: str
    server: str
    proxy_host: Optional[str] = None
    proxy_port: Optional[int] = None
    proxy_user: Optional[str] = None
    proxy_pass: Optional[str] = None

class IkariamAccountCreate(IkariamAccountBase):
    password: str

class IkariamAccount(IkariamAccountBase):
    id: int
    user_id: int
    is_active: bool
    last_login: Optional[datetime] = None
    created_at: datetime

    class Config:
        orm_mode = True
