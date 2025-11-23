# model/arrival_generator.py

import random
import numpy as np

class ArrivalGenerator:
    """Генератор прихода групп посетителей"""
    
    def __init__(self, lambda_rate: float, seed: int = None):
        """
        lambda_rate: интенсивность потока (групп/час)
        seed: для воспроизводимости результатов
        """
        self.lambda_rate = lambda_rate
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
    
    def generate_next_arrival_time(self) -> float:
        """
        Генерирует время до следующего прихода (в часах)
        Экспоненциальное распределение
        """
        return np.random.exponential(1.0 / self.lambda_rate)
    
    def generate_interarrival_times(self, duration: float) -> list:
        """
        Генерирует все межприбытийные интервалы на период duration
        Возвращает список времён прихода
        """
        arrival_times = []
        current_time = 0.0
        
        while current_time < duration:
            interarrival = self.generate_next_arrival_time()
            current_time += interarrival
            if current_time < duration:
                arrival_times.append(current_time)
        
        return arrival_times