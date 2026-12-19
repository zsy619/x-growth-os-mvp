from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.status import (
    ASSET_TYPES,
    CONTENT_LANGUAGES,
    CONTENT_STATUSES,
    CONTENT_TYPES,
    INITIAL_CONTENT_STATUSES,
    PUBLICATION_DATA_SOURCES,
)


class AssetIn(BaseModel):
    asset_type: str = "IMAGE"
    uri: str = Field(min_length=1)
    alt_text: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("asset_type")
    @classmethod
    def validate_asset_type(cls, value: str) -> str:
        if value not in ASSET_TYPES:
            raise ValueError(f"asset_type must be one of {', '.join(ASSET_TYPES)}")
        return value


class ContentCreate(BaseModel):
    content_type: str
    language: str
    body: str = Field(min_length=1)
    title: str | None = None
    source_urls: list[str] = Field(default_factory=list)
    visual_brief: str | None = None
    visual_metadata: dict[str, Any] = Field(default_factory=dict)
    quality_score: int | None = Field(default=None, ge=1, le=100)
    research_item_id: UUID | None = None
    status: str = "DRAFTED"
    reviewer_notes: str | None = None
    assets: list[AssetIn] = Field(default_factory=list)

    @field_validator("content_type")
    @classmethod
    def validate_content_type(cls, value: str) -> str:
        if value not in CONTENT_TYPES:
            raise ValueError(f"content_type must be one of {', '.join(CONTENT_TYPES)}")
        return value

    @field_validator("language")
    @classmethod
    def validate_language(cls, value: str) -> str:
        if value not in CONTENT_LANGUAGES:
            raise ValueError(f"language must be one of {', '.join(CONTENT_LANGUAGES)}")
        return value

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        if value not in INITIAL_CONTENT_STATUSES:
            raise ValueError(f"status must be one of {', '.join(INITIAL_CONTENT_STATUSES)}")
        return value


class ContentStatusUpdate(BaseModel):
    status: str
    reviewer_notes: str | None = None

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        if value not in CONTENT_STATUSES:
            raise ValueError(f"status must be one of {', '.join(CONTENT_STATUSES)}")
        return value


class AssetOut(BaseModel):
    id: UUID
    draft_id: UUID
    asset_type: str
    uri: str
    alt_text: str | None
    metadata: dict[str, Any]
    created_at: datetime


class PublicationOut(BaseModel):
    id: UUID
    draft_id: UUID | None
    platform_post_id: str | None
    post_url: str | None
    published_at: datetime | None
    language: str | None
    impressions: int | None
    engagements: int | None
    likes: int | None
    reposts: int | None
    replies: int | None
    profile_visits: int | None
    follows: int | None
    data_source: str | None
    notes: str | None
    created_at: datetime


class ContentOut(BaseModel):
    id: UUID
    research_item_id: UUID | None
    content_type: str
    language: str
    title: str | None
    body: str
    source_urls: list[str]
    visual_brief: str | None
    visual_metadata: dict[str, Any]
    quality_score: int | None
    status: str
    reviewer_notes: str | None
    created_at: datetime
    updated_at: datetime
    assets: list[AssetOut] = Field(default_factory=list)
    publications: list[PublicationOut] = Field(default_factory=list)


class ContentListOut(BaseModel):
    items: list[ContentOut]
    total: int
    limit: int
    offset: int


class PublicationCreate(BaseModel):
    draft_id: UUID
    platform_post_id: str | None = None
    post_url: str | None = None
    published_at: datetime | None = None
    language: str | None = None
    impressions: int | None = Field(default=None, ge=0)
    engagements: int | None = Field(default=None, ge=0)
    likes: int | None = Field(default=None, ge=0)
    reposts: int | None = Field(default=None, ge=0)
    replies: int | None = Field(default=None, ge=0)
    profile_visits: int | None = Field(default=None, ge=0)
    follows: int | None = Field(default=None, ge=0)
    data_source: str = "MANUAL"
    notes: str | None = None

    @field_validator("language")
    @classmethod
    def validate_language(cls, value: str | None) -> str | None:
        if value is not None and value not in CONTENT_LANGUAGES:
            raise ValueError(f"language must be one of {', '.join(CONTENT_LANGUAGES)}")
        return value

    @field_validator("data_source")
    @classmethod
    def validate_data_source(cls, value: str) -> str:
        if value not in PUBLICATION_DATA_SOURCES:
            raise ValueError(f"data_source must be one of {', '.join(PUBLICATION_DATA_SOURCES)}")
        return value


class PublicationListOut(BaseModel):
    items: list[PublicationOut]
    total: int
    limit: int
    offset: int
