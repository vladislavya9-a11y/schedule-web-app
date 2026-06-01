from .base import ScheduleLoader
from models import Lesson, LessonType, db

class LocalDbLoader(ScheduleLoader):
    def is_available(self) -> bool:
        # Проверяем, есть ли соединение с БД и есть ли хоть одно занятие
        try:
            return db.session.query(Lesson).first() is not None
        except:
            return False
    
    def load_schedule_for_group(self, group_identifier: str) -> List[Dict]:
        # Здесь group_identifier – это student_id или группа
        # В вашей модели студент привязан к преподавателям, но для простоты можно вернуть все занятия
        lessons = Lesson.query.all()
        result = []
        for ls in lessons:
            result.append({
                'subject': ls.subject_name,
                'type': ls.lesson_type.name if ls.lesson_type else '',
                'teacher': ls.teacher_name,
                'day_of_week': ls.day_of_week,
                'start_time': ls.start_time.strftime('%H:%M'),
                'end_time': ls.end_time.strftime('%H:%M'),
                'room': ls.room_number or '',
                'building': ls.building or '',
                'address': ls.address or ''
            })
        return result