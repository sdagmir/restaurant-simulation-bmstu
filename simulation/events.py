# simulation/events.py

from dataclasses import dataclass
from typing import Any

@dataclass
class Event:
    """Событие в системе"""
    time: float           # Время события
    event_type: str       # Тип события
    data: Any = None      # Дополнительные данные
    
    def __lt__(self, other):
        """Для сортировки в очереди приоритетов"""
        return self.time < other.time
    
    def __repr__(self):
        return f"Event({self.event_type} at {self.time:.4f})"

# Типы событий
class EventType:
    GROUP_ARRIVAL = "GROUP_ARRIVAL"
    ROBOT_SERVICE_END = "ROBOT_SERVICE_END"
    CASHIER_SERVICE_END = "CASHIER_SERVICE_END"