from blueprint_dao.database import get_database_session, Video


def get_video_messages_by_user_id(user_id: int):
    session = get_database_session()
    try:
        result = session.query(Video).filter_by(user_id = user_id).all()
        videos = []
        for video in result:
            videos.append({
                'id': video.id,
                'user_id': video.user_id,
                'video_name': video.video_name,
                'classes': eval(video.classes),
                'seconds': video.seconds,
                'is_processed': video.is_processed
            })
        session.close()
        return {'TF': 'T', 'videos': videos}
    except Exception as e:
        session.rollback()
        session.close()
        return {'TF': 'F', 'error': str(e)}