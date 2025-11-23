# model/restaurant_system.py

from model.group import Group
from model.arrival_generator import ArrivalGenerator
from model.waiting_zone import WaitingZone
from model.robot_service import RobotService
from model.cashier_service import CashierService
from simulation.engine import SimulationEngine
from simulation.events import EventType
from stats.collector import StatisticsCollector

class RestaurantSystem:
    """Главная система ресторана"""
    
    def __init__(self):
        # Компоненты системы
        self.arrival_generator = None
        self.waiting_zone = None
        self.robot_service = None
        self.cashier_service = None
        self.statistics = StatisticsCollector()
        self.engine = SimulationEngine()
        
        # Параметры
        self.params = {}
    
    def initialize(self, params: dict):
        """
        Инициализация системы с параметрами
        
        params должен содержать:
        - lambda_arrival: интенсивность потока (групп/час)
        - n_max: размер зоны ожидания
        - num_robots: количество роботов
        - num_cashiers: количество касс
        - robot_service_mean: среднее время обслуживания роботом (мин)
        - robot_service_std: стандартное отклонение (мин)
        - cashier_payment_mean: среднее время оплаты (мин)
        - cashier_payment_std: стандартное отклонение (мин)
        - seed: для воспроизводимости (опционально)
        """
        self.params = params
        
        self.arrival_generator = ArrivalGenerator(
            lambda_rate=params['lambda_arrival'],
            seed=params.get('seed', None)
        )
        
        self.waiting_zone = WaitingZone(
            max_capacity=params['n_max']
        )
        
        self.robot_service = RobotService(
            num_robots=params['num_robots'],
            slots_per_robot=3,
            service_mean=params['robot_service_mean'],
            service_std=params['robot_service_std']
        )
        
        self.cashier_service = CashierService(
            num_cashiers=params['num_cashiers'],
            payment_mean=params['cashier_payment_mean'],
            payment_std=params['cashier_payment_std']
        )
        
        self.engine.register_handler(EventType.GROUP_ARRIVAL, self.handle_group_arrival)
        self.engine.register_handler(EventType.ROBOT_SERVICE_END, self.handle_robot_service_end)
        self.engine.register_handler(EventType.CASHIER_SERVICE_END, self.handle_cashier_service_end)
        
        self.statistics.reset()
        self.engine.reset()
        Group._id_counter = 0 
    
    def run_simulation(self, duration: float) -> dict:
        """
        Запуск одного прогона моделирования
        duration: длительность в часах
        
        Возвращает словарь с результатами
        """
        arrival_times = self.arrival_generator.generate_interarrival_times(duration)
        
        for arrival_time in arrival_times:
            group = Group(arrival_time=arrival_time)
            self.engine.schedule_event(arrival_time, EventType.GROUP_ARRIVAL, group)
        
        self.engine.run(simulation_duration=duration)
        
        results = self.statistics.get_summary()
        
        results['robot_utilization'] = self.robot_service.get_utilization(duration)
        results['cashier_utilization'] = self.cashier_service.get_utilization(duration)
        
        return results
    
    def handle_group_arrival(self, event):
        """Обработка прихода группы"""
        group = event.data
        current_time = event.time
        
        self.statistics.record_arrival(group)
        
        # Проверяем, можем ли принять в зону ожидания
        if self.robot_service.has_free_slot():
            # Есть свободный слот — сразу на обслуживание
            group.service_start_time = current_time
            service_end_time = self.robot_service.start_service(current_time)
            self.engine.schedule_event(service_end_time, EventType.ROBOT_SERVICE_END, group)
        
        elif self.waiting_zone.can_accept():
            # Нет свободного слота, но есть место в очереди
            self.waiting_zone.add_group(group, current_time)
        
        else:
            # Отказ — нет места в зоне ожидания
            group.was_rejected = True
            self.statistics.record_rejection(group)
    
    def handle_robot_service_end(self, event):
        """Обработка окончания обслуживания роботом"""
        group = event.data
        current_time = event.time
        
        group.service_end_time = current_time
        
        # Освобождаем слот робота
        self.robot_service.finish_service()
        
        # Проверяем, есть ли группы в очереди H1
        if not self.waiting_zone.is_empty():
            next_group = self.waiting_zone.get_next_group()
            next_group.service_start_time = current_time
            service_end_time = self.robot_service.start_service(current_time)
            self.engine.schedule_event(service_end_time, EventType.ROBOT_SERVICE_END, next_group)
        
        # Группа идёт к кассам
        if self.cashier_service.has_free_cashier():
            # Есть свободная касса — сразу на оплату
            group.cashier_service_start_time = current_time
            payment_end_time = self.cashier_service.start_payment(current_time)
            self.engine.schedule_event(payment_end_time, EventType.CASHIER_SERVICE_END, group)
        else:
            # Нет свободной кассы — в очередь
            self.cashier_service.add_to_queue(group, current_time)
    
    def handle_cashier_service_end(self, event):
        """Обработка окончания оплаты"""
        group = event.data
        current_time = event.time
        
        group.cashier_service_end_time = current_time
        group.exit_time = current_time
        
        # Освобождаем кассу
        self.cashier_service.finish_payment()
        
        # Фиксируем завершение обслуживания
        self.statistics.record_service_complete(group)
        
        # Проверяем, есть ли группы в очереди H2
        if not self.cashier_service.is_queue_empty():
            next_group = self.cashier_service.get_next_from_queue()
            next_group.cashier_service_start_time = current_time
            payment_end_time = self.cashier_service.start_payment(current_time)
            self.engine.schedule_event(payment_end_time, EventType.CASHIER_SERVICE_END, next_group)