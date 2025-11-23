# model/cashier_service.py

import numpy as np
from typing import List, Optional
from model.group import Group

class CashierService:
    """Система касс самообслуживания"""
    
    def __init__(self, num_cashiers: int, 
                 payment_mean: float = 3.0, payment_std: float = 0.5):
        """
        num_cashiers: количество касс (P)
        payment_mean: среднее время оплаты (минуты)
        payment_std: стандартное отклонение (минуты)
        """
        self.num_cashiers = num_cashiers
        self.busy_cashiers = 0
        self.cashier_queue: List[Group] = []
        
        # Параметры времени оплаты
        self.payment_mean = payment_mean / 60.0  
        self.payment_std = payment_std / 60.0
        
        # Статистика
        self.total_busy_time = 0.0
        self.payment_count = 0
    
    def has_free_cashier(self) -> bool:
        """Есть ли свободная касса"""
        return self.busy_cashiers < self.num_cashiers
    
    def add_to_queue(self, group: Group, current_time: float):
        """Добавить группу в очередь к кассам"""
        group.cashier_queue_enter_time = current_time
        self.cashier_queue.append(group)
    
    def get_next_from_queue(self) -> Optional[Group]:
        """Взять следующую группу из очереди"""
        if len(self.cashier_queue) == 0:
            return None
        return self.cashier_queue.pop(0)
    
    def occupy_cashier(self):
        """Занять кассу"""
        if self.busy_cashiers < self.num_cashiers:
            self.busy_cashiers += 1
    
    def release_cashier(self):
        """Освободить кассу"""
        if self.busy_cashiers > 0:
            self.busy_cashiers -= 1
    
    def generate_payment_time(self) -> float:
        """
        Генерирует время оплаты (в часах)
        Нормальное распределение
        """
        payment_time = np.random.normal(self.payment_mean, self.payment_std)
        return max(0.005, payment_time)  # Минимум 0.005 часа (18 сек)
    
    def start_payment(self, current_time: float) -> float:
        """
        Начать оплату
        Возвращает время окончания оплаты
        """
        if not self.has_free_cashier():
            raise Exception("Нет свободных касс!")
        
        self.occupy_cashier()
        payment_duration = self.generate_payment_time()
        end_time = current_time + payment_duration
        
        self.payment_count += 1
        self.total_busy_time += payment_duration
        
        return end_time
    
    def finish_payment(self):
        """Завершить оплату (освободить кассу)"""
        self.release_cashier()
    
    def get_utilization(self, total_simulation_time: float) -> float:
        """
        Коэффициент загрузки касс
        total_simulation_time: общее время моделирования (часы)
        """
        if total_simulation_time == 0 or self.payment_count == 0:
            return 0.0
        
        max_possible_time = self.num_cashiers * total_simulation_time
        utilization = self.total_busy_time / max_possible_time
        
        return min(utilization, 1.0)
    
    def get_queue_length(self) -> int:
        """Длина очереди к кассам"""
        return len(self.cashier_queue)
    
    def is_queue_empty(self) -> bool:
        """Пуста ли очередь"""
        return len(self.cashier_queue) == 0