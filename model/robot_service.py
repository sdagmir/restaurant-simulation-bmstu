# model/robot_service.py

import numpy as np
from typing import Optional

class RobotService:
    """Система роботов-официантов"""
    
    def __init__(self, num_robots: int, slots_per_robot: int = 3,
                 service_mean: float = 45.0, service_std: float = 10.0):
        """
        num_robots: количество роботов (R)
        slots_per_robot: сколько столов ведёт один робот
        service_mean: среднее время обслуживания (минуты)
        service_std: стандартное отклонение (минуты)
        """
        self.num_robots = num_robots
        self.slots_per_robot = slots_per_robot
        self.total_capacity = num_robots * slots_per_robot
        self.busy_slots = 0
        
        # Параметры времени обслуживания
        self.service_mean = service_mean / 60.0  
        self.service_std = service_std / 60.0
        
        # Статистика
        self.total_busy_time = 0.0
        self.service_count = 0
    
    def has_free_slot(self) -> bool:
        """Есть ли свободный слот"""
        return self.busy_slots < self.total_capacity
    
    def occupy_slot(self):
        """Занять слот"""
        if self.busy_slots < self.total_capacity:
            self.busy_slots += 1
    
    def release_slot(self):
        """Освободить слот"""
        if self.busy_slots > 0:
            self.busy_slots -= 1
    
    def generate_service_time(self) -> float:
        """
        Генерирует время обслуживания (в часах)
        Нормальное распределение, обрезанное снизу нулём
        """
        service_time = np.random.normal(self.service_mean, self.service_std)
        return max(0.01, service_time)  
    
    def start_service(self, current_time: float) -> float:
        """
        Начать обслуживание группы
        Возвращает время окончания обслуживания
        """
        if not self.has_free_slot():
            raise Exception("Нет свободных слотов для обслуживания!")
        
        self.occupy_slot()
        service_duration = self.generate_service_time()
        end_time = current_time + service_duration
        
        self.service_count += 1
        self.total_busy_time += service_duration
        
        return end_time
    
    def finish_service(self):
        """Завершить обслуживание (освободить слот)"""
        self.release_slot()
    
    def get_utilization(self, total_simulation_time: float) -> float:
        """
        Коэффициент загрузки системы роботов
        total_simulation_time: общее время моделирования (часы)
        """
        if total_simulation_time == 0 or self.service_count == 0:
            return 0.0
        
        max_possible_time = self.total_capacity * total_simulation_time
        utilization = self.total_busy_time / max_possible_time

        return min(utilization, 1.0)
    
    def get_current_load(self) -> float:
        """Текущая загрузка (доля занятых слотов)"""
        return self.busy_slots / self.total_capacity