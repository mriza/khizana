"""Model data Khizana (Pydantic) yang cocok dengan skema zotero.sqlite."""

from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field


class ItemType(str, Enum):
    """Tipe item yang relevan dari zotero.sqlite (itemTypes.typeName)."""

    JOURNAL_ARTICLE = "journalArticle"
    BOOK = "book"
    BOOK_SECTION = "bookSection"
    CONFERENCE_PAPER = "conferencePaper"
    DISSERTATION = "dissertation"
    THESIS = "thesis"
    PREPRINT = "preprint"
    REPORT = "report"
    MAGAZINE_ARTICLE = "magazineArticle"
    NEWSPAPER_ARTICLE = "newspaperArticle"
    WEB_PAGE = "webPage"
    ARTWORK = "artwork"
    AUDIO_RECORDING = "audioRecording"
    BLOG_POST = "blogPost"
    CASE = "case"
    EMAIL = "email"
    ENCYCLOPEDIA_ARTICLE = "encyclopediaArticle"
    FILM = "film"
    FORUM_POST = "forumPost"
    HEARING = "hearing"
    LETTER = "letter"
    MAP = "map"
    PATENT = "patent"
    PODCAST = "podcast"
    PROGRAMMING = "programming"
    STATUTE = "statute"
    VIDEO_RECORDING = "videoRecording"
    OTHER = "other"


class Item(BaseModel):
    """Satu item referensi, cocok dengan tabel `items` di zotero.sqlite."""

    item_id: int = Field(..., description="Primary key itemID dari zotero.sqlite")
    key: str = Field(..., description="Zotero itemKey, mis. ABC123")
    title: str = Field(default="", description="Judul item")
    item_type: ItemType = Field(default=ItemType.OTHER)
    creators: list[dict] = Field(default_factory=list)
    collections: list[str] = Field(default_factory=list)
    collection_keys: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    date: str | None = Field(default=None, description="Field date Zotero, mis. 2024-05-01")
    doi: str | None = Field(default=None)
    abstract: str = Field(default="")
    date_added: str | None = Field(default=None)
    date_modified: str | None = Field(default=None)
    library_id: int = Field(default=1)
    attachment_path: Path | None = Field(default=None)

    model_config = {"use_enum_values": True}


class Collection(BaseModel):
    """Satu koleksi, cocok dengan tabel `collections` di zotero.sqlite."""

    collection_id: int
    key: str
    name: str
    parent_id: int | None = None
    library_id: int = 1
