# model/group.py

class Group:
    """Класс представляет группу посетителей"""
    
    _id_counter = 0  
    
    def __init__(self, arrival_time: float):
        Group._id_counter += 1
        self.group_id = Group._id_counter
        self.arrival_time = arrival_time
        
        # Временные метки жизненного цикла
        self.queue_enter_time = None
        self.service_start_time = None
        self.service_end_time = None
        self.cashier_queue_enter_time = None
        self.cashier_service_start_time = None
        self.cashier_service_end_time = None
        self.exit_time = None
        
        # Статус
        self.was_rejected = False
    
    def get_waiting_time_h1(self) -> float:
        """Время ожидания в очереди H1"""
        if self.queue_enter_time is None or self.service_start_time is None:
            return 0.0
        return self.service_start_time - self.queue_enter_time
    
    def get_waiting_time_h2(self) -> float:
        """Время ожидания в очереди H2 (у касс)"""
        if self.cashier_queue_enter_time is None or self.cashier_service_start_time is None:
            return 0.0
        return self.cashier_service_start_time - self.cashier_queue_enter_time
    
    def get_total_system_time(self) -> float:
        """Полное время в системе"""
        if self.exit_time is None:
            return 0.0
        return self.exit_time - self.arrival_time
    
    def __repr__(self):
        return f"Group(id={self.group_id}, arrival={self.arrival_time:.2f})"