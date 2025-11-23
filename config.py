# config.py

# Параметры по умолчанию
DEFAULT_PARAMS = {
    'lambda_arrival': 10.0,        # групп/час
    'n_max': 5,                    # мест в зоне ожидания
    'num_robots': 3,               # роботов
    'num_cashiers': 2,             # касс
    'simulation_time': 8.0,        # часов (смена)
    'robot_service_mean': 45.0,    # минут
    'robot_service_std': 10.0,     # минут
    'cashier_payment_mean': 3.0,   # минут
    'cashier_payment_std': 0.5,    # минут
    'seed': 42
}