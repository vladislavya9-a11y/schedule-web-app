from abc import ABC, abstractmethod
from typing import List, Dict, Optional

class ScheduleLoader(ABC):
    """Абстрактный загрузчик расписания"""
    
    @abstractmethod
    def load_schedule_for_group(self, group_identifier: str) -> List[Dict]:
        """
        Возвращает расписание для группы/студента в унифицированном формате.
        Формат каждой записи:
        {
            'subject': str,
            'type': str,        # 'Лекция', 'Практика', ...
            'teacher': str,
            'day_of_week': int, # 1-7
            'start_time': str,  # '09:00'
            'end_time': str,
            'room': str,
            'building': str,
            'address': str
        }
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Может ли загрузчик сейчас работать (например, доступен ли сайт/БД)"""
        pass