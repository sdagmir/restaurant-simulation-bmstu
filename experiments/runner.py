# experiments/runner.py

import pandas as pd
from typing import List, Dict
from model.restaurant_system import RestaurantSystem

class ExperimentRunner:
    """Запуск серий экспериментов"""
    
    def __init__(self):
        self.restaurant = RestaurantSystem()
    
    def run_multiple_simulations(self, params: dict, num_runs: int = 20) -> pd.DataFrame:
        """
        Запустить несколько прогонов с одинаковыми параметрами
        
        params: параметры системы
        num_runs: количество прогонов
        
        Возвращает DataFrame с результатами всех прогонов
        """
        results_list = []
        
        for run_id in range(num_runs):
            # Меняем seed для каждого прогона
            params_copy = params.copy()
            params_copy['seed'] = params.get('seed', 42) + run_id
            
            # Инициализируем и запускаем
            self.restaurant.initialize(params_copy)
            results = self.restaurant.run_simulation(duration=params['simulation_time'])
            
            # Добавляем номер прогона
            results['run_id'] = run_id + 1
            results_list.append(results)
        
        return pd.DataFrame(results_list)
    
    def calculate_statistics(self, df: pd.DataFrame) -> dict:
        """
        Рассчитать статистику по серии прогонов
        
        df: DataFrame с результатами
        
        Возвращает словарь со средними и стд. отклонениями
        """
        stats = {}
        
        columns_of_interest = [
            'total_arrivals', 'total_served', 'total_rejected',
            'rejection_probability', 'avg_waiting_time_h1_minutes',
            'avg_waiting_time_h2_minutes', 'avg_system_time_minutes',
            'robot_utilization', 'cashier_utilization'
        ]
        
        for col in columns_of_interest:
            stats[f'{col}_mean'] = df[col].mean()
            stats[f'{col}_std'] = df[col].std()
        
        return stats
    
    def vary_parameter(self, base_params: dict, param_name: str, 
                      param_values: List, num_runs: int = 20) -> pd.DataFrame:
        """
        Варьировать один параметр и собрать результаты
        
        base_params: базовые параметры
        param_name: имя варьируемого параметра
        param_values: список значений параметра
        num_runs: количество прогонов для каждого значения
        
        Возвращает DataFrame с агрегированными результатами
        """
        summary_list = []
        
        for value in param_values:
            print(f"Эксперимент с {param_name} = {value}...")
            
            # Создаём параметры с новым значением
            params = base_params.copy()
            params[param_name] = value
            
            # Запускаем серию прогонов
            df_runs = self.run_multiple_simulations(params, num_runs)
            
            # Рассчитываем статистику
            stats = self.calculate_statistics(df_runs)
            stats[param_name] = value
            summary_list.append(stats)
        
        return pd.DataFrame(summary_list)
    
    def compare_configurations(self, configurations: List[Dict], 
                              config_names: List[str],
                              num_runs: int = 20) -> pd.DataFrame:
        """
        Сравнить несколько конфигураций системы
        
        configurations: список словарей параметров
        config_names: названия конфигураций
        num_runs: количество прогонов для каждой
        
        Возвращает DataFrame со сравнением
        """
        summary_list = []
        
        for config, name in zip(configurations, config_names):
            print(f"Тестирование конфигурации '{name}'...")
            
            df_runs = self.run_multiple_simulations(config, num_runs)
            stats = self.calculate_statistics(df_runs)
            stats['configuration'] = name
            summary_list.append(stats)
        
        return pd.DataFrame(summary_list)