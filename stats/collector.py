# statistics/collector.py

from typing import List
from model.group import Group

class StatisticsCollector:
    """Сборщик статистики системы"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Сброс всей статистики"""
        self.total_arrivals = 0
        self.total_served = 0
        self.total_rejected = 0
        
        self.waiting_times_h1: List[float] = []
        self.waiting_times_h2: List[float] = []
        self.system_times: List[float] = []
        
        self.all_groups: List[Group] = []
    
    def record_arrival(self, group: Group):
        """Зафиксировать приход группы"""
        self.total_arrivals += 1
        self.all_groups.append(group)
    
    def record_rejection(self, group: Group):
        """Зафиксировать отказ в обслуживании"""
        self.total_rejected += 1
    
    def record_service_complete(self, group: Group):
        """Зафиксировать завершение полного обслуживания"""
        self.total_served += 1
        
        # Время ожидания в H1
        wait_h1 = group.get_waiting_time_h1()
        if wait_h1 > 0:
            self.waiting_times_h1.append(wait_h1)
        
        # Время ожидания в H2
        wait_h2 = group.get_waiting_time_h2()
        if wait_h2 > 0:
            self.waiting_times_h2.append(wait_h2)
        
        # Полное время в системе
        sys_time = group.get_total_system_time()
        if sys_time > 0:
            self.system_times.append(sys_time)
    
    def get_rejection_probability(self) -> float:
        """Вероятность отказа"""
        if self.total_arrivals == 0:
            return 0.0
        return self.total_rejected / self.total_arrivals
    
    def get_average_waiting_time_h1(self) -> float:
        """Среднее время ожидания в очереди H1 (часы)"""
        if len(self.waiting_times_h1) == 0:
            return 0.0
        return sum(self.waiting_times_h1) / len(self.waiting_times_h1)
    
    def get_average_waiting_time_h2(self) -> float:
        """Среднее время ожидания в очереди H2 (часы)"""
        if len(self.waiting_times_h2) == 0:
            return 0.0
        return sum(self.waiting_times_h2) / len(self.waiting_times_h2)
    
    def get_average_system_time(self) -> float:
        """Среднее время в системе (часы)"""
        if len(self.system_times) == 0:
            return 0.0
        return sum(self.system_times) / len(self.system_times)
    
    def get_summary(self) -> dict:
        """Получить сводку всех показателей"""
        return {
            'total_arrivals': self.total_arrivals,
            'total_served': self.total_served,
            'total_rejected': self.total_rejected,
            'rejection_probability': self.get_rejection_probability(),
            'avg_waiting_time_h1_hours': self.get_average_waiting_time_h1(),
            'avg_waiting_time_h1_minutes': self.get_average_waiting_time_h1() * 60,
            'avg_waiting_time_h2_hours': self.get_average_waiting_time_h2(),
            'avg_waiting_time_h2_minutes': self.get_average_waiting_time_h2() * 60,
            'avg_system_time_hours': self.get_average_system_time(),
            'avg_system_time_minutes': self.get_average_system_time() * 60
        }