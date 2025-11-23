# simulation/engine.py

import heapq
from typing import Callable, List
from simulation.events import Event

class SimulationEngine:
    """Движок дискретно-событийного моделирования"""
    
    def __init__(self):
        self.current_time = 0.0
        self.event_queue: List[Event] = []
        self.event_handlers = {}
    
    def reset(self):
        """Сброс состояния движка"""
        self.current_time = 0.0
        self.event_queue = []
    
    def schedule_event(self, event_time: float, event_type: str, data=None):
        """Запланировать событие"""
        event = Event(time=event_time, event_type=event_type, data=data)
        heapq.heappush(self.event_queue, event)
    
    def register_handler(self, event_type: str, handler: Callable):
        """Зарегистрировать обработчик для типа события"""
        self.event_handlers[event_type] = handler
    
    def run(self, simulation_duration: float):
        """
        Главный цикл моделирования
        simulation_duration: длительность моделирования (часы)
        """
        while self.event_queue and self.current_time < simulation_duration:
            # Берём следующее событие
            event = heapq.heappop(self.event_queue)
            
            # Проверяем, не вышли ли за границу времени
            if event.time > simulation_duration:
                break
            
            # Обновляем модельное время
            self.current_time = event.time
            
            # Обрабатываем событие
            if event.event_type in self.event_handlers:
                self.event_handlers[event.event_type](event)
    
    def get_current_time(self) -> float:
        """Текущее модельное время"""
        return self.current_time
    
    def has_events(self) -> bool:
        """Есть ли ещё события в очереди"""
        return len(self.event_queue) > 0