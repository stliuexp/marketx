from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

SentimentLabel = Literal["pos", "neu", "neg"]

class Metrics(BaseModel):
    likes: int = 0
    collects: int = 0
    comments_count: int = 0
    shares: int = 0

class Author(BaseModel):
    id: str
    name: str
    desc: str = ""

class Comment(BaseModel):
    text: str
    likes: int = 0

class MediaInfo(BaseModel):
    image_count: int = 0
    has_video: bool = False

class Note(BaseModel):
    note_id: str
    platform: str
    url: str
    title: str
    content: str
    tags: list[str] = Field(default_factory=list)
    author: Author
    publish_time: datetime
    crawl_time: datetime
    metrics: Metrics
    comments: list[Comment] = Field(default_factory=list)
    media: MediaInfo = Field(default_factory=MediaInfo)

class Sellpoint(BaseModel):
    label: str
    category: str
    sentiment: SentimentLabel

class ContentFlags(BaseModel):
    has_before_after: bool = False
    has_tutorial: bool = False
    has_comparison: bool = False
    has_ingredient: bool = False

class Sentiment(BaseModel):
    overall: SentimentLabel = "neu"
    per_aspect: dict[str, float] = Field(default_factory=dict)

class PainPoint(BaseModel):
    text: str
    category: str

class PriceMention(BaseModel):
    amount: float
    context: str = ""
    product_ref: str = ""

class Persona(BaseModel):
    age_range: str = ""
    gender: str = ""
    skin_type: str = ""
    identity_tags: list[str] = Field(default_factory=list)

class Evidence(BaseModel):
    field: str
    quote: str
    note_id: str

class Features(BaseModel):
    note_id: str
    sellpoints: list[Sellpoint] = Field(default_factory=list)
    content_elements: ContentFlags = Field(default_factory=ContentFlags)
    sentiment: Sentiment = Field(default_factory=Sentiment)
    pain_points: list[PainPoint] = Field(default_factory=list)
    demands: list[str] = Field(default_factory=list)
    price_mentions: list[PriceMention] = Field(default_factory=list)
    persona: Persona = Field(default_factory=Persona)
    evidence: list[Evidence] = Field(default_factory=list)
