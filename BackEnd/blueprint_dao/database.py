import os

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.dialects.mysql import MEDIUMTEXT

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key = True)
    name = Column(String(16), nullable = False)
    password = Column(String(64), nullable = False)

base_url = (
    f'mysql+pymysql://'
    f'{os.getenv("MYSQL_USER")}:'
    f'{os.getenv("MYSQL_PASSWORD")}@'
    f'{os.getenv("MYSQL_HOST")}:{os.getenv("MYSQL_PORT")}/'
    f'{os.getenv("MYSQL_DATABASE")}'
)
class Video(Base):
    __tablename__ = 'videos'

    id = Column(Integer, primary_key = True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable = False)
    video_name = Column(String(128), nullable = False)
    classes = Column(String(256), nullable = False)
    seconds = Column(Integer, nullable = False)
    is_processed = Column(Boolean, nullable = False)

class VideoResult(Base):
    __tablename__ = 'video_results'

    id = Column(Integer, primary_key = True)
    video_id = Column(Integer, ForeignKey('videos.id'), nullable = False)
    result = Column(MEDIUMTEXT, nullable = False)

engine = create_engine(base_url)
Base.metadata.create_all(engine)

def get_database_session() -> scoped_session:
    session = sessionmaker(bind = engine)
    session = scoped_session(session)

    return session


