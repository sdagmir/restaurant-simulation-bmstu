# model/waiting_zone.py

from typing import List, Optional
from model.group import Group

class WaitingZone:
    """Зона ожидания с ограниченной вместимостью"""
    
    def __init__(self, max_capacity: int):
        self.max_capacity = max_capacity
        self.current_queue: List[Group] = []
    
    def can_accept(self) -> bool:
        """Можно ли принять ещё одну группу"""
        return len(self.current_queue) < self.max_capacity
    
    def add_group(self, group: Group, current_time: float) -> bool:
        """
        Добавить группу в очередь
        Возвращает True если успешно, False если отказ
        """
        if not self.can_accept():
            group.was_rejected = True
            return False
        
        group.queue_enter_time = current_time
        self.current_queue.append(group)
        return True
    
    def get_next_group(self) -> Optional[Group]:
        """Взять следующую группу из очереди (FIFO)"""
        if len(self.current_queue) == 0:
            return None
        return self.current_queue.pop(0)
    
    def get_queue_length(self) -> int:
        """Текущая длина очереди"""
        return len(self.current_queue)
    
    def is_empty(self) -> bool:
        """Пуста ли очередь"""
        return len(self.current_queue) == 0