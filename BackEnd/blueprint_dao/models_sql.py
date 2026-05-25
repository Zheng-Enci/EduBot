from blueprint_dao.database import get_database_session, Video, VideoResult


def get_video_seconds_and_classes(user_id: int, video_name: str) -> dict:
    session = get_database_session()
    result = session.query(Video.seconds, Video.classes).filter_by(user_id = user_id, video_name = video_name).first()
    session.close()
    return {'seconds': result[0], 'classes': eval(result[1])}

def get_video_id_by_user_id_and_video_name(user_id: int, video_name: str) -> dict:
    session = get_database_session()
    try:
        result = session.query(Video.id).filter_by(user_id = user_id, video_name = video_name).first()
        session.close()
        return {"TF": 'T', "video_id": result[0]}
    except Exception as e:
        session.close()
        return {"TF": 'F', "error": str(e)}

def add_video_result(video_id: int, result: str) -> dict:
    session = get_database_session()
    try:
        video_result = VideoResult(video_id = video_id, result = result)
        session.add(video_result)
        session.commit()
        session.close()
        return {"TF": 'T'}
    except Exception as e:
        session.rollback()
        session.close()
        return {"TF": 'F', "error": str(e)}

def get_the_not_processed_video_names() -> dict:
    session = get_database_session()
    try:
        result = session.query(Video.user_id, Video.video_name).filter_by(is_processed = False).all()
        session.close()
        return {"TF": 'T', "video_names": [str(user_id) + '_' + video_name for user_id, video_name in result]}
    except Exception as e:
        session.close()
        return {"TF": 'F', "error": str(e)}

def update_video_is_processed_to_true(video_id: int) -> dict:
    session = get_database_session()
    try:
        session.query(Video).filter_by(id = video_id).update({'is_processed': True})
        session.commit()
        session.close()
        return {"TF": 'T'}
    except Exception as e:
        session.rollback()
        session.close()
        return {"TF": 'F', "error": str(e)}

