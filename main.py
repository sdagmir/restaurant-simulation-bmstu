import streamlit as st
import pandas as pd
from experiments.runner import ExperimentRunner
from config import DEFAULT_PARAMS
from visualizations.plots import RestaurantPlots

st.set_page_config(
    page_title="Моделирование ресторана с роботами",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Главный заголовок */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #FF6B6B;
        text-align: center;
        padding: 1rem 0;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #FF6B6B 0%, #4ECDC4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Карточки метрик */
    div[data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 600;
        color: #FF6B6B;
    }
    
    div[data-testid="stMetricDelta"] {
        font-size: 1rem;
        color: #4ECDC4;
    }
    
    /* Кнопки */
    .stButton > button {
        width: 100%;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.75rem;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(255, 107, 107, 0.4);
    }
    
    /* Боковая панель */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #F8F9FA 0%, #FFFFFF 100%);
    }
    
    /* Разделители */
    hr {
        margin: 2rem 0;
        border: none;
        height: 2px;
        background: linear-gradient(90deg, #FF6B6B 0%, #4ECDC4 100%);
    }
    
    /* Табы */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
        font-size: 1.1rem;
        padding: 1rem 2rem;
        border-radius: 10px 10px 0 0;
    }
    
    /* Таблицы */
    .dataframe {
        font-size: 0.95rem;
    }
    
    /* Информационные блоки */
    .stAlert {
        border-radius: 10px;
        padding: 1.5rem;
    }
    
    /* Заголовки секций */
    h2 {
        color: #FF6B6B;
        font-weight: 600;
        padding-bottom: 0.5rem;
        border-bottom: 3px solid #4ECDC4;
        margin-bottom: 1.5rem;
    }
    
    h3 {
        color: #4ECDC4;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">🤖 Моделирование ресторана с роботами-официантами</h1>', 
            unsafe_allow_html=True)

# Инициализация session_state
if 'results_computed' not in st.session_state:
    st.session_state.results_computed = False
if 'df_results' not in st.session_state:
    st.session_state.df_results = None
if 'stats' not in st.session_state:
    st.session_state.stats = None
if 'params' not in st.session_state:
    st.session_state.params = None

# ==================== БОКОВАЯ ПАНЕЛЬ ====================
with st.sidebar:
    st.markdown("### ⚙️ Конфигурация системы")
    st.markdown("---")
    
    with st.expander("📊 Параметры потока", expanded=True):
        lambda_arrival = st.slider(
            "Интенсивность (групп/час)",
            min_value=5.0, max_value=20.0, value=10.0, step=1.0,
            help="Среднее количество групп посетителей, приходящих в час"
        )
        
        n_max = st.slider(
            "Размер зоны ожидания (мест)",
            min_value=2, max_value=15, value=5, step=1,
            help="Максимальное количество групп в очереди у входа"
        )
    
    with st.expander("🤖 Параметры обслуживания", expanded=True):
        num_robots = st.slider(
            "Количество роботов",
            min_value=1, max_value=8, value=3, step=1,
            help="Каждый робот ведёт до 3 столов одновременно"
        )
        
        robot_service_mean = st.slider(
            "Время обслуживания (мин)",
            min_value=20.0, max_value=90.0, value=45.0, step=5.0,
            help="Среднее время полного обслуживания за столом"
        )
    
    with st.expander("💳 Параметры касс", expanded=True):
        num_cashiers = st.slider(
            "Количество касс",
            min_value=1, max_value=5, value=2, step=1,
            help="Количество касс самообслуживания"
        )
    
    st.markdown("---")
    
    with st.expander("🎲 Параметры эксперимента", expanded=True):
        simulation_time = st.slider(
            "Длительность смены (часов)",
            min_value=4.0, max_value=12.0, value=8.0, step=1.0
        )
        
        num_runs = st.number_input(
            "Количество прогонов",
            min_value=5, max_value=50, value=20, step=5,
            help="Больше прогонов = точнее результат"
        )
    
    st.markdown("---")
    run_button = st.button("🚀 **ЗАПУСТИТЬ МОДЕЛИРОВАНИЕ**", type="primary", use_container_width=True)
    
    if st.session_state.results_computed:
        st.success("✅ Результаты готовы!")
        st.info(f"📊 Выполнено {len(st.session_state.df_results)} прогонов")

# ==================== ОСНОВНАЯ ОБЛАСТЬ ====================

if run_button:
    params = {
        'lambda_arrival': lambda_arrival,
        'n_max': n_max,
        'num_robots': num_robots,
        'num_cashiers': num_cashiers,
        'simulation_time': simulation_time,
        'robot_service_mean': robot_service_mean,
        'robot_service_std': 10.0,
        'cashier_payment_mean': 3.0,
        'cashier_payment_std': 0.5,
        'seed': 42
    }
    
    runner = ExperimentRunner()
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text('⏳ Инициализация моделирования...')
    progress_bar.progress(10)
    
    with st.spinner('🔄 Выполняется моделирование...'):
        df_results = runner.run_multiple_simulations(params, num_runs=num_runs)
        progress_bar.progress(80)
        
        stats = runner.calculate_statistics(df_results)
        progress_bar.progress(100)
    
    status_text.empty()
    progress_bar.empty()
    
    st.session_state.results_computed = True
    st.session_state.df_results = df_results
    st.session_state.stats = stats
    st.session_state.params = params
    
    st.balloons()
    st.success(f'✅ Моделирование завершено! Выполнено **{num_runs}** прогонов')

# ==================== ОТОБРАЖЕНИЕ РЕЗУЛЬТАТОВ ====================

if st.session_state.results_computed:
    df_results = st.session_state.df_results
    stats = st.session_state.stats
    params = st.session_state.params
    
    st.markdown("---")
    
    # Ключевые показатели
    st.markdown("## 📊 Ключевые показатели эффективности")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🚫 Вероятность отказа",
            value=f"{stats['rejection_probability_mean']:.2%}",
            delta=f"±{stats['rejection_probability_std']:.2%}",
            delta_color="inverse"
        )
    
    with col2:
        st.metric(
            label="⏰ Время ожидания H1",
            value=f"{stats['avg_waiting_time_h1_minutes_mean']:.1f} мин",
            delta=f"±{stats['avg_waiting_time_h1_minutes_std']:.1f}",
            delta_color="inverse"
        )
    
    with col3:
        st.metric(
            label="🤖 Загрузка роботов",
            value=f"{stats['robot_utilization_mean']:.1%}",
            delta=f"±{stats['robot_utilization_std']:.1%}",
            delta_color="normal"
        )
    
    with col4:
        st.metric(
            label="💳 Загрузка касс",
            value=f"{stats['cashier_utilization_mean']:.1%}",
            delta=f"±{stats['cashier_utilization_std']:.1%}",
            delta_color="normal"
        )
    
    st.markdown("---")
    
    # Табы для визуализации
    tab1, tab2, tab3 = st.tabs(["📈 Основные графики", "📉 Динамика по прогонам", "📋 Детальные данные"])
    
    with tab1:
        st.markdown("### Распределения показателей и корреляции")
        fig_main = RestaurantPlots.plot_main_results(df_results, stats)
        st.pyplot(fig_main)
    
    with tab2:
        st.markdown("### Изменение показателей по прогонам")
        fig_time = RestaurantPlots.plot_time_series(df_results)
        st.pyplot(fig_time)
    
    with tab3:
        st.markdown("### Полная таблица результатов всех прогонов")
        
        display_df = df_results[[
            'run_id', 'total_arrivals', 'total_served', 'total_rejected',
            'rejection_probability', 'avg_waiting_time_h1_minutes',
            'avg_system_time_minutes', 'robot_utilization', 'cashier_utilization'
        ]].copy()
        
        display_df.columns = [
            '№', 'Пришло', 'Обслужено', 'Отказано',
            'P(отказ)', 'Ожид. H1', 'В системе', 'Загр. роботов', 'Загр. касс'
        ]
        
        # Форматирование
        display_df['P(отказ)'] = display_df['P(отказ)'].apply(lambda x: f'{x:.2%}')
        display_df['Ожид. H1'] = display_df['Ожид. H1'].apply(lambda x: f'{x:.1f}')
        display_df['В системе'] = display_df['В системе'].apply(lambda x: f'{x:.1f}')
        display_df['Загр. роботов'] = display_df['Загр. роботов'].apply(lambda x: f'{x:.1%}')
        display_df['Загр. касс'] = display_df['Загр. касс'].apply(lambda x: f'{x:.1%}')
        
        st.dataframe(display_df, use_container_width=True, height=400)
    
    st.markdown("---")
    
    # ==================== СРАВНИТЕЛЬНЫЕ ЭКСПЕРИМЕНТЫ ====================
    
    st.markdown("## 🔬 Сравнительные эксперименты")
    st.markdown("Исследуйте влияние различных параметров на производительность системы")
    
    col_exp1, col_exp2 = st.columns([3, 1])
    
    with col_exp1:
        experiment_type = st.selectbox(
            "🎯 Выберите параметр для исследования:",
            ["Количество роботов", "Размер зоны ожидания", "Количество касс"],
            help="Система проведёт серию экспериментов с разными значениями выбранного параметра"
        )
    
    with col_exp2:
        comparison_runs = st.number_input(
            "Прогонов на точку:",
            min_value=5, max_value=30, value=10, step=5
        )
    
    if st.button("▶️ **ЗАПУСТИТЬ СРАВНИТЕЛЬНЫЙ ЭКСПЕРИМЕНТ**", type="primary", use_container_width=True):
        runner = ExperimentRunner()
        
        exp_progress = st.progress(0)
        exp_status = st.empty()
        
        with st.spinner('🔄 Выполняется серия экспериментов...'):
            if experiment_type == "Количество роботов":
                values = [2, 3, 4, 5, 6]
                df_comparison = runner.vary_parameter(
                    params, 'num_robots', values, num_runs=comparison_runs
                )
                x_col = 'num_robots'
                x_label = 'Количество роботов'
            
            elif experiment_type == "Размер зоны ожидания":
                values = [3, 5, 7, 10, 15]
                df_comparison = runner.vary_parameter(
                    params, 'n_max', values, num_runs=comparison_runs
                )
                x_col = 'n_max'
                x_label = 'Размер зоны ожидания'
            
            else:
                values = [1, 2, 3, 4]
                df_comparison = runner.vary_parameter(
                    params, 'num_cashiers', values, num_runs=comparison_runs
                )
                x_col = 'num_cashiers'
                x_label = 'Количество касс'
            
            exp_progress.progress(100)
        
        exp_progress.empty()
        exp_status.empty()
        
        st.success('✅ Сравнительный эксперимент завершён!')
        
        # Графики
        fig_comparison = RestaurantPlots.plot_comparison_results(df_comparison, x_col, x_label)
        st.pyplot(fig_comparison)
        
        # Таблица
        st.markdown("### 📊 Сводная таблица результатов")

        comparison_display = df_comparison[[
            x_col, 'rejection_probability_mean', 'rejection_probability_std',
            'avg_waiting_time_h1_minutes_mean', 'avg_waiting_time_h1_minutes_std',
            'robot_utilization_mean', 'cashier_utilization_mean'
        ]].copy()

        comparison_display.columns = [
            x_label, 'P(отказ) среднее', 'P(отказ) ст.откл.',
            'Ожидание H1 среднее', 'Ожидание H1 ст.откл.',
            'Загр. роботов', 'Загр. касс'
        ]

        # Форматирование
        comparison_display['P(отказ) среднее'] = comparison_display['P(отказ) среднее'].apply(lambda x: f'{x:.2%}')
        comparison_display['P(отказ) ст.откл.'] = comparison_display['P(отказ) ст.откл.'].apply(lambda x: f'{x:.2%}')
        comparison_display['Ожидание H1 среднее'] = comparison_display['Ожидание H1 среднее'].apply(lambda x: f'{x:.1f}')
        comparison_display['Ожидание H1 ст.откл.'] = comparison_display['Ожидание H1 ст.откл.'].apply(lambda x: f'{x:.1f}')
        comparison_display['Загр. роботов'] = comparison_display['Загр. роботов'].apply(lambda x: f'{x:.1%}')
        comparison_display['Загр. касс'] = comparison_display['Загр. касс'].apply(lambda x: f'{x:.1%}')

        st.dataframe(comparison_display, use_container_width=True)

else:
    # ==================== ПРИВЕТСТВЕННАЯ СТРАНИЦА ====================
    
    col_welcome1, col_welcome2 = st.columns([2, 1])
    
    with col_welcome1:
        st.info("👈 **Настройте параметры в боковой панели и нажмите 'Запустить моделирование'**")
        
        st.markdown("## 📖 О системе")
        
        st.markdown("""
        ### 🏪 Модель ресторана с роботами-официантами
        
        Дискретно-событийная имитационная модель системы массового обслуживания (СМО) 
        для ресторана с автоматизированным обслуживанием.
        
        #### 🎯 Компоненты системы:
        
        - **🚶 Поток посетителей** — группы прибывают по пуассоновскому потоку
        - **🏠 Зона ожидания** — ограниченная очередь у входа
        - **🤖 Роботы-официанты** — каждый ведёт до 3 столов одновременно
        - **💳 Кассы самообслуживания** — для оплаты счёта
        
        #### 📊 Показатели эффективности:
        
        - **Вероятность отказа** — доля групп, не получивших обслуживание
        - **Время ожидания** — среднее время в очередях
        - **Загрузка оборудования** — коэффициент использования ресурсов
        - **Пропускная способность** — количество обслуженных групп
        """)
    
    with col_welcome2:
        st.markdown("### 🚀 Быстрый старт")
        
        st.markdown("""
        **1️⃣ Настройка**
        - Откройте боковую панель
        - Задайте параметры системы
        
        **2️⃣ Запуск**
        - Нажмите кнопку запуска
        - Дождитесь результатов
        
        **3️⃣ Анализ**
        - Изучите метрики
        - Просмотрите графики
        - Проведите эксперименты
        """)
        
        st.markdown("### 📚 Методология")
        st.markdown("""
        - Дискретно-событийное моделирование
        - Статистический анализ (20+ прогонов)
        - Сравнительные эксперименты
        - Визуализация результатов
        """)