from sqlalchemy import Column, BigInteger, String, JSON
from database.db import Base

class GuildSettings(Base):
    __tablename__ = "guild_settings"

    id = Column(BigInteger, primary_key=True)  # guild_id
    prefix = Column(String, default="!")
    features = Column(JSON, default=lambda: [])  # Список включённых функций
