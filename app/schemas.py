from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict

from .models import ChapterStatus, RSVPStatus


class GroupCreate(BaseModel):
    name: str
    year_label: str
    location: str = "Wake Forest, NC"


class GroupRead(GroupCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class MemberCreate(BaseModel):
    dad_name: str
    daughter_name: str
    dad_guide_name: Optional[str] = None
    daughter_guide_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[str] = None


class MemberRead(MemberCreate):
    id: int
    group_id: int
    model_config = ConfigDict(from_attributes=True)


class ChapterCreate(BaseModel):
    title: str
    description: Optional[str] = None
    source: str = "group"
    event_date: Optional[date] = None
    start_time: Optional[str] = None
    location: Optional[str] = None
    official_y_guides_event: bool = False


class ChapterRead(ChapterCreate):
    id: int
    group_id: int
    status: ChapterStatus
    model_config = ConfigDict(from_attributes=True)


class RSVPUpdate(BaseModel):
    status: RSVPStatus


class ReviewCreate(BaseModel):
    submitted_by: str
    highlight: Optional[str] = None
    change_next_time: Optional[str] = None
    funny_moment: Optional[str] = None
    kids_favorite: Optional[str] = None


class ChatRequest(BaseModel):
    message: str


class ChapterUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[date] = None
    start_time: Optional[str] = None
    location: Optional[str] = None
    packing_list: Optional[str] = None
    agenda: Optional[str] = None
