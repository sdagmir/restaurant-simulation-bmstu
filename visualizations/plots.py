# visualization/plots.py

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np


sns.set_style("whitegrid")
plt.rcParams['font.size'] = 10
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['legend.fontsize'] = 9
plt.rcParams['figure.facecolor'] = 'white'

class RestaurantPlots:
    """Класс для создания визуализаций результатов моделирования"""
    
    @staticmethod
    def plot_main_results(df_results: pd.DataFrame, stats: dict) -> plt.Figure:
        """
        Главная панель с 4 графиками результатов
        """
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 3, hspace=0.7, wspace=0.3)
        
        ax1 = fig.add_subplot(gs[0, :2])
        n, bins, patches = ax1.hist(df_results['rejection_probability'], 
                                    bins=20, color='#FF6B6B', alpha=0.7, 
                                    edgecolor='black', linewidth=1.2)
        
        cm = plt.cm.Reds
        bin_centers = 0.5 * (bins[:-1] + bins[1:])
        col = bin_centers - min(bin_centers)
        col /= max(col)
        for c, p in zip(col, patches):
            plt.setp(p, 'facecolor', cm(c))
        
        ax1.axvline(stats['rejection_probability_mean'], 
                   color='darkred', linestyle='--', linewidth=2.5, 
                   label=f'Среднее: {stats["rejection_probability_mean"]:.2%}')
        ax1.set_xlabel('Вероятность отказа', fontweight='bold')
        ax1.set_ylabel('Частота', fontweight='bold')
        ax1.set_title('📊 Распределение вероятности отказа', fontsize=13, fontweight='bold')
        ax1.legend(frameon=True, shadow=True)
        ax1.grid(alpha=0.3, linestyle='--')
        
        ax2 = fig.add_subplot(gs[1, :2])
        n, bins, patches = ax2.hist(df_results['avg_waiting_time_h1_minutes'], 
                                    bins=20, color='#4ECDC4', alpha=0.7,
                                    edgecolor='black', linewidth=1.2)
        
        cm = plt.cm.Blues
        bin_centers = 0.5 * (bins[:-1] + bins[1:])
        col = bin_centers - min(bin_centers)
        col /= max(col)
        for c, p in zip(col, patches):
            plt.setp(p, 'facecolor', cm(c))
        
        ax2.axvline(stats['avg_waiting_time_h1_minutes_mean'],
                   color='darkblue', linestyle='--', linewidth=2.5,
                   label=f'Среднее: {stats["avg_waiting_time_h1_minutes_mean"]:.1f} мин')
        ax2.set_xlabel('Среднее время ожидания (минуты)', fontweight='bold')
        ax2.set_ylabel('Частота', fontweight='bold')
        ax2.set_title('⏰ Распределение времени ожидания в очереди H1', fontsize=13, fontweight='bold')
        ax2.legend(frameon=True, shadow=True)
        ax2.grid(alpha=0.3, linestyle='--')
        
        ax3 = fig.add_subplot(gs[0, 2])
        n, bins, patches = ax3.hist(df_results['robot_utilization'], 
                                    bins=15, orientation='horizontal',
                                    color='#95E1D3', alpha=0.8,
                                    edgecolor='black', linewidth=1.2)
        
        ax3.axhline(stats['robot_utilization_mean'],
                   color='darkgreen', linestyle='--', linewidth=2.5,
                   label=f'{stats["robot_utilization_mean"]:.1%}')
        ax3.set_ylabel('Коэффициент загрузки', fontweight='bold')
        ax3.set_xlabel('Частота', fontweight='bold')
        ax3.set_title('🤖 Загрузка\nроботов', fontsize=12, fontweight='bold')
        ax3.legend(frameon=True, shadow=True, loc='upper right')
        ax3.grid(alpha=0.3, linestyle='--')
        
        ax4 = fig.add_subplot(gs[1, 2])
        n, bins, patches = ax4.hist(df_results['cashier_utilization'], 
                                    bins=15, orientation='horizontal',
                                    color='#FFE66D', alpha=0.8,
                                    edgecolor='black', linewidth=1.2)
        
        ax4.axhline(stats['cashier_utilization_mean'],
                   color='darkorange', linestyle='--', linewidth=2.5,
                   label=f'{stats["cashier_utilization_mean"]:.1%}')
        ax4.set_ylabel('Коэффициент загрузки', fontweight='bold')
        ax4.set_xlabel('Частота', fontweight='bold')
        ax4.set_title('💳 Загрузка\nкасс', fontsize=12, fontweight='bold')
        ax4.legend(frameon=True, shadow=True, loc='upper right')
        ax4.grid(alpha=0.3, linestyle='--')
        
        ax5 = fig.add_subplot(gs[2, :])
        scatter = ax5.scatter(df_results['robot_utilization'], 
                            df_results['rejection_probability'],
                            c=df_results['avg_waiting_time_h1_minutes'],
                            cmap='YlOrRd', s=100, alpha=0.7,
                            edgecolors='black', linewidth=1)
        
        z = np.polyfit(df_results['robot_utilization'], 
                      df_results['rejection_probability'], 1)
        p = np.poly1d(z)
        ax5.plot(df_results['robot_utilization'].sort_values(), 
                p(df_results['robot_utilization'].sort_values()),
                "r--", alpha=0.8, linewidth=2, label='Тренд')
        
        cbar = plt.colorbar(scatter, ax=ax5)
        cbar.set_label('Время ожидания H1 (мин)', rotation=270, labelpad=20, fontweight='bold')
        
        ax5.set_xlabel('Загрузка роботов', fontweight='bold')
        ax5.set_ylabel('Вероятность отказа', fontweight='bold')
        ax5.set_title('🔍 Корреляция: Загрузка роботов vs Вероятность отказа (цвет = время ожидания)', 
                     fontsize=13, fontweight='bold')
        ax5.legend(frameon=True, shadow=True)
        ax5.grid(alpha=0.3, linestyle='--')
        
        return fig
    
    @staticmethod
    def plot_comparison_results(df_comparison: pd.DataFrame, 
                               x_col: str, x_label: str) -> plt.Figure:
        """
        Графики для сравнительных экспериментов
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        
        colors = ['#FF6B6B', '#4ECDC4', '#95E1D3', '#FFE66D']
        
        # График 1: Вероятность отказа
        axes[0, 0].plot(df_comparison[x_col], 
                       df_comparison['rejection_probability_mean'],
                       marker='o', linewidth=3, markersize=10, 
                       color=colors[0], label='Среднее')
        axes[0, 0].fill_between(df_comparison[x_col],
                               df_comparison['rejection_probability_mean'] - df_comparison['rejection_probability_std'],
                               df_comparison['rejection_probability_mean'] + df_comparison['rejection_probability_std'],
                               alpha=0.3, color=colors[0], label='±1 ст.откл.')
        
        for i, row in df_comparison.iterrows():
            axes[0, 0].annotate(f'{row["rejection_probability_mean"]:.2%}',
                              xy=(row[x_col], row['rejection_probability_mean']),
                              xytext=(0, 10), textcoords='offset points',
                              ha='center', fontsize=9, fontweight='bold',
                              bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))
        
        axes[0, 0].set_xlabel(x_label, fontweight='bold', fontsize=12)
        axes[0, 0].set_ylabel('Вероятность отказа', fontweight='bold', fontsize=12)
        axes[0, 0].set_title('📉 Влияние на вероятность отказа', fontsize=13, fontweight='bold')
        axes[0, 0].legend(frameon=True, shadow=True)
        axes[0, 0].grid(alpha=0.3, linestyle='--')
        
        # График 2: Время ожидания
        axes[0, 1].plot(df_comparison[x_col],
                       df_comparison['avg_waiting_time_h1_minutes_mean'],
                       marker='s', linewidth=3, markersize=10,
                       color=colors[1], label='Среднее')
        axes[0, 1].fill_between(df_comparison[x_col],
                               df_comparison['avg_waiting_time_h1_minutes_mean'] - df_comparison['avg_waiting_time_h1_minutes_std'],
                               df_comparison['avg_waiting_time_h1_minutes_mean'] + df_comparison['avg_waiting_time_h1_minutes_std'],
                               alpha=0.3, color=colors[1], label='±1 ст.откл.')
        
        for i, row in df_comparison.iterrows():
            axes[0, 1].annotate(f'{row["avg_waiting_time_h1_minutes_mean"]:.1f}',
                              xy=(row[x_col], row['avg_waiting_time_h1_minutes_mean']),
                              xytext=(0, 10), textcoords='offset points',
                              ha='center', fontsize=9, fontweight='bold',
                              bbox=dict(boxstyle='round,pad=0.5', facecolor='lightblue', alpha=0.7))
        
        axes[0, 1].set_xlabel(x_label, fontweight='bold', fontsize=12)
        axes[0, 1].set_ylabel('Среднее время ожидания (мин)', fontweight='bold', fontsize=12)
        axes[0, 1].set_title('⏰ Влияние на время ожидания в H1', fontsize=13, fontweight='bold')
        axes[0, 1].legend(frameon=True, shadow=True)
        axes[0, 1].grid(alpha=0.3, linestyle='--')
        
        # График 3: Загрузка оборудования (линии)
        ax3 = axes[1, 0]
        ax3.plot(df_comparison[x_col],
                df_comparison['robot_utilization_mean'],
                marker='o', linewidth=3, markersize=10,
                color=colors[2], label='Роботы')
        ax3.plot(df_comparison[x_col],
                df_comparison['cashier_utilization_mean'],
                marker='s', linewidth=3, markersize=10,
                color=colors[3], label='Кассы')
        
        ax3.axhline(y=0.8, color='red', linestyle=':', linewidth=2, alpha=0.7, label='Критический уровень (80%)')
        
        ax3.set_xlabel(x_label, fontweight='bold', fontsize=12)
        ax3.set_ylabel('Коэффициент загрузки', fontweight='bold', fontsize=12)
        ax3.set_title('📊 Влияние на загрузку оборудования', fontsize=13, fontweight='bold')
        ax3.legend(frameon=True, shadow=True)
        ax3.grid(alpha=0.3, linestyle='--')
        ax3.set_ylim(0, 1.1)
        
        # График 4: Барчарт сравнение всех метрик (нормализованные)
        ax4 = axes[1, 1]
        
        # Нормализация данных для сравнения
        metrics = {
            'P(отказ)': df_comparison['rejection_probability_mean'].values,
            'Время ожид.': df_comparison['avg_waiting_time_h1_minutes_mean'].values / df_comparison['avg_waiting_time_h1_minutes_mean'].max(),
            'Загр. роботов': df_comparison['robot_utilization_mean'].values,
            'Загр. касс': df_comparison['cashier_utilization_mean'].values
        }
        
        x_pos = np.arange(len(df_comparison))
        width = 0.2
        
        for i, (label, values) in enumerate(metrics.items()):
            offset = width * (i - 1.5)
            bars = ax4.bar(x_pos + offset, values, width, 
                          label=label, alpha=0.8, edgecolor='black', linewidth=1)
            
            for bar in bars:
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.2f}',
                        ha='center', va='bottom', fontsize=8, fontweight='bold')
        
        ax4.set_xlabel(x_label, fontweight='bold', fontsize=12)
        ax4.set_ylabel('Нормализованное значение', fontweight='bold', fontsize=12)
        ax4.set_title('📈 Сравнение всех метрик (нормализованные)', fontsize=13, fontweight='bold')
        ax4.set_xticks(x_pos)
        ax4.set_xticklabels(df_comparison[x_col].values)
        ax4.legend(frameon=True, shadow=True, loc='upper left')
        ax4.grid(alpha=0.3, linestyle='--', axis='y')
        
        plt.tight_layout()
        return fig
    
    @staticmethod
    def plot_time_series(df_results: pd.DataFrame) -> plt.Figure:
        """
        Временные ряды показателей по прогонам
        """
        fig, axes = plt.subplots(2, 1, figsize=(14, 8))
        
        # График 1: Вероятность отказа по прогонам
        axes[0].plot(df_results['run_id'], df_results['rejection_probability'],
                    marker='o', linewidth=2, markersize=6, color='#FF6B6B')
        axes[0].axhline(df_results['rejection_probability'].mean(),
                       color='darkred', linestyle='--', linewidth=2,
                       label=f'Среднее: {df_results["rejection_probability"].mean():.2%}')
        axes[0].fill_between(df_results['run_id'],
                            df_results['rejection_probability'].mean() - df_results['rejection_probability'].std(),
                            df_results['rejection_probability'].mean() + df_results['rejection_probability'].std(),
                            alpha=0.2, color='red')
        axes[0].set_xlabel('Номер прогона', fontweight='bold')
        axes[0].set_ylabel('Вероятность отказа', fontweight='bold')
        axes[0].set_title('📊 Динамика вероятности отказа по прогонам', fontsize=13, fontweight='bold')
        axes[0].legend(frameon=True, shadow=True)
        axes[0].grid(alpha=0.3, linestyle='--')
        
        # График 2: Время ожидания по прогонам
        axes[1].plot(df_results['run_id'], df_results['avg_waiting_time_h1_minutes'],
                    marker='s', linewidth=2, markersize=6, color='#4ECDC4')
        axes[1].axhline(df_results['avg_waiting_time_h1_minutes'].mean(),
                       color='darkblue', linestyle='--', linewidth=2,
                       label=f'Среднее: {df_results["avg_waiting_time_h1_minutes"].mean():.1f} мин')
        axes[1].fill_between(df_results['run_id'],
                            df_results['avg_waiting_time_h1_minutes'].mean() - df_results['avg_waiting_time_h1_minutes'].std(),
                            df_results['avg_waiting_time_h1_minutes'].mean() + df_results['avg_waiting_time_h1_minutes'].std(),
                            alpha=0.2, color='blue')
        axes[1].set_xlabel('Номер прогона', fontweight='bold')
        axes[1].set_ylabel('Время ожидания (мин)', fontweight='bold')
        axes[1].set_title('⏰ Динамика времени ожидания по прогонам', fontsize=13, fontweight='bold')
        axes[1].legend(frameon=True, shadow=True)
        axes[1].grid(alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        return fig