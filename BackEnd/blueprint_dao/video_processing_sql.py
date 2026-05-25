from blueprint_dao.database import get_database_session, Video


def add_video_to_db(user_id: int, video_name: str, classes: str, seconds: int, is_processed: bool) -> dict:
    session = get_database_session()
    try:
        video = Video(
            user_id = user_id, video_name = video_name,
            classes = classes, seconds = seconds,
            is_processed = is_processed
        )
        session.add(video)
        session.commit()
        session.close()
        return {'TF': 'T'}
    except Exception as e:
        session.rollback()
        session.close()
        return {'TF': 'F', 'error': str(e)}

def is_video_name_not_in_db_by_user_id(user_id: int, video_name: str) -> dict:
    session = get_database_session()
    try:
        result = session.query(Video).filter_by(user_id = user_id, video_name = video_name).first()
        session.close()
        if result is None:
            return {'TF': 'T'}
        else:
            return {'TF': 'F', 'error': None}
    except Exception as e:
        session.rollback()
        session.close()
        return {'TF': 'F', 'error': str(e)}