import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import os

# Настройка страницы
st.set_page_config(page_title="PetStory Product Dashboard", layout="wide", page_icon="🐾")

# Функция для получения абсолютного пути к файлу относительно dashboard.py
def get_file_path(filename):
    base_path = os.path.dirname(__file__)
    # Пробуем прямой путь
    path = os.path.join(base_path, filename)
    if os.path.exists(path):
        return path
    
    # Если это путь с подпапками (например, Televet/other data/...), 
    # пробуем поискать только по имени файла в корне
    just_filename = os.path.basename(filename)
    root_path = os.path.join(base_path, just_filename)
    if os.path.exists(root_path):
        return root_path
        
    return path # Возвращаем исходный, если ничего не нашли, для вывода ошибки

st.sidebar.title("🚀 PetStory Admin")
mode = st.sidebar.selectbox("Выберите режим анализа", [
    "📈 Televet Performance (2024-2025)",
    "🍱 Рекомендации кормов (Ноябрь 2025)",
    "👥 Анализ сегментов (Users)", 
    "🩺 NPS Врачи (Doctors)"
])

if mode == "📈 Televet Performance (2024-2025)":
    st.title("📈 Televet: Динамика и Performance 2024")
    st.markdown("Анализ ключевых бизнес-метрик: выручка, конверсии, синергия с MARS.")

    @st.cache_data
    def load_perf_data():
        file_path = get_file_path("Televet/other data/Televet Data - Televet All 25.csv")
        try:
            if not os.path.exists(file_path):
                st.error(f"Файл не найден. Пожалуйста, убедитесь, что 'Televet Data - Televet All 25.csv' загружен.")
                return None
            
            # Пытаемся прочитать с разными кодировками и разделителями
            try:
                df = pd.read_csv(file_path, sep=None, engine='python', encoding='utf-8')
            except:
                df = pd.read_csv(file_path, sep=None, engine='python', encoding='cp1251')
            
            # Очистка имен колонок
            df.columns = [str(c).strip() for c in df.columns]
            
            # Транспонируем, если данные в строках
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            
            # Находим колонку с названиями метрик (обычно первая)
            metric_col = df.columns[0]
            
            metrics = {}
            for _, row in df.iterrows():
                metric_name = str(row[metric_col]).strip()
                if metric_name and metric_name != 'nan':
                    row_vals = []
                    for m in months:
                        # Ищем колонку, которая содержит название месяца
                        m_col = [c for c in df.columns if m.lower() in c.lower()]
                        if m_col:
                            val = row[m_col[0]]
                            # Очистка значения
                            if pd.isna(val) or val == '': row_vals.append(0)
                            elif isinstance(val, str):
                                val = val.replace('\xa0', '').replace(' ', '').replace('%', '').replace(',', '.')
                                try: row_vals.append(float(val))
                                except: row_vals.append(0)
                            else: row_vals.append(val)
                    if row_vals:
                        metrics[metric_name] = row_vals
            
            # Создаем DataFrame с месяцами
            df_perf = pd.DataFrame(metrics)
            # Добавляем названия месяцев (только те, что нашли)
            found_months = [m for m in months if any(m.lower() in c.lower() for c in df.columns)]
            df_perf.index = found_months[:len(df_perf)]
            df_perf.index.name = 'Month'
            return df_perf.reset_index()
        except Exception as e:
            st.error(f"Ошибка при обработке CSV: {e}")
            with st.expander("Отладочная информация"):
                st.write(e)
            return None
            
            # Очистка имен колонок (убираем лишние пробелы)
            df.columns = [c.strip() for c in df.columns]
            
            # Нам нужны строки с метриками и колонки с месяцами
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            
            # Функция для очистки числовых данных (убираем неразрывные пробелы, символы валют и % )
            def clean_val(val):
                if pd.isna(val) or val == '': return 0
                if isinstance(val, str):
                    val = val.replace('\xa0', '').replace(' ', '').replace('%', '').replace(',', '.')
                    try:
                        return float(val)
                    except:
                        return 0
                return val

            # Транспонируем для удобства визуализации (Месяцы в строки)
            metrics = {}
            for index, row in df.iterrows():
                metric_name = str(row.iloc[0]).strip()
                if metric_name and metric_name != 'nan':
                    values = [clean_val(row[m]) for m in months if m in df.columns]
                    metrics[metric_name] = values
            
            df_perf = pd.DataFrame(metrics, index=[m for m in months if m in df.columns])
            df_perf.index.name = 'Month'
            return df_perf.reset_index()
        except Exception as e:
            st.error(f"Ошибка при обработке CSV: {e}")
            return None

    df_perf = load_perf_data()

    if df_perf is not None:
        # 1. Метрики верхнего уровня (Ноябрь как последний полный месяц в данных)
        last_month = df_perf.iloc[10] # Nov (index 10)
        prev_month = df_perf.iloc[9]  # Oct

        col1, col2, col3, col4 = st.columns(4)
        
        # Выручка
        rev_val = last_month.get('Revenue', 0)
        rev_delta = rev_val - prev_month.get('Revenue', 0)
        col1.metric("Revenue (Nov)", f"{int(rev_val):,} ₽", f"{int(rev_delta):,} ₽")

        # Успешные консультации
        cons_val = last_month.get('Cons succes', 0)
        cons_delta = cons_val - prev_month.get('Cons succes', 0)
        col2.metric("Success Cons (Nov)", int(cons_val), int(cons_delta))

        # Reco Mars %
        reco_val = last_month.get('Reco Mars, %', 0)
        reco_delta = reco_val - prev_month.get('Reco Mars, %', 0)
        col3.metric("Reco MARS %", f"{int(reco_val)}%", f"{int(reco_delta)}%")

        # Profit
        profit_val = last_month.get('Profit', 0)
        col4.metric("Profit (Nov)", f"{int(profit_val):,} ₽")

        # 2. Графики динамики
        tab1, tab2, tab3 = st.tabs(["💰 Экономика", "📊 Воронка", "🐕 Синергия MARS"])

        with tab1:
            st.subheader("Динамика выручки и прибыли")
            fig_rev = px.line(df_perf, x='Month', y=['Revenue', 'Profit'], 
                              labels={'value': 'Рубли', 'Month': 'Месяц'},
                              color_discrete_map={'Revenue': '#2ecc71', 'Profit': '#e74c3c'},
                              markers=True)
            st.plotly_chart(fig_rev, use_container_width=True)

        with tab2:
            st.subheader("Воронка консультаций (Starts vs Success)")
            fig_cons = px.bar(df_perf, x='Month', y=['Cons Total', 'Cons succes'], 
                             barmode='group',
                             labels={'value': 'Кол-во', 'Month': 'Месяц'},
                             color_discrete_sequence=['#3498db', '#2ecc71'])
            st.plotly_chart(fig_cons, use_container_width=True)
            
            st.info("💡 Обратите внимание на ноябрь: резкий рост Cons Total при стабильном Cons Success. Нужно проверить качество трафика.")

        with tab3:
            st.subheader("Доля рекомендаций продуктов MARS")
            fig_mars = px.area(df_perf, x='Month', y='Reco Mars, %', 
                              title="Процент консультаций с рекомендацией MARS",
                              labels={'Reco Mars, %': '% рекомендаций'},
                              color_discrete_sequence=['#f39c12'])
            st.plotly_chart(fig_mars, use_container_width=True)

        # 3. Доп аналитика по врачам
        st.subheader("🩺 Специализации врачей (Доля успешных)")
        spec_cols = ['Терапевт успешные', 'Диетолог', 'Дерматолог', 'Зоопсихолог', 'Хирург', 'Офтальмолог']
        # Берем данные за последний месяц (Nov)
        spec_data = last_month[[c for c in spec_cols if c in last_month.index]]
        fig_spec = px.pie(values=spec_data.values, names=spec_data.index, hole=0.4,
                         color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_spec, use_container_width=True)

elif mode == "🍱 Рекомендации кормов (Ноябрь 2025)":
    st.title("🍱 Анализ рекомендаций кормов (Ноябрь 2025)")
    st.markdown("Анализ того, что ветеринары рекомендуют питомцам в рамках консультаций.")

    @st.cache_data
    def load_reco_data():
        file_name = get_file_path("Televet Реко Марс - Ноябрь.csv")
        try:
            if not os.path.exists(file_name):
                st.error(f"Файл не найден по пути: {file_name}")
                return None
            # Читаем с автоматическим определением разделителя
            df = pd.read_csv(file_name, sep=None, engine='python', encoding='utf-8')
            
            # Очистка данных в колонке recommended_food
            def clean_reco_food(val):
                if pd.isna(val) or val == '\\N' or val == '': return []
                # Убираем скобки {} и кавычки, затем сплитим по запятой
                val = str(val).strip('{}').replace('\"', '')
                return [i.strip() for i in val.split(',') if i.strip()]
            
            df['recommended_food_list'] = df['recommended_food'].apply(clean_reco_food)
            return df
        except Exception as e:
            st.error(f"Ошибка при загрузке данных: {e}")
            return None

    df_reco = load_reco_data()

    if df_reco is not None:
        # Метрики верхнего уровня
        total_cons = len(df_reco)
        with_reco = len(df_reco[df_reco['recommended_food_list'].apply(len) > 0])
        reco_pct = (with_reco / total_cons) * 100 if total_cons > 0 else 0

        col1, col2, col3 = st.columns(3)
        col1.metric("Всего консультаций", total_cons)
        col2.metric("С рекомендацией корма", with_reco)
        col3.metric("% рекомендаций", f"{round(reco_pct, 1)}%")

        # Подготовка данных для топа
        all_reco_foods = []
        for row in df_reco['recommended_food_list']:
            all_reco_foods.extend(row)
        
        reco_counts = pd.Series(all_reco_foods).value_counts().reset_index()
        reco_counts.columns = ['Корм', 'Количество']

        # 1. Топ-15 кормов
        st.subheader("🏆 Топ-15 рекомендуемых кормов")
        fig_top_food = px.bar(reco_counts.head(15), x='Количество', y='Корм', 
                             orientation='h', color='Количество',
                             color_continuous_scale='Viridis',
                             text='Количество')
        fig_top_food.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_top_food, use_container_width=True)

        # 2. Распределение по специализациям
        st.subheader("🩺 Рекомендации по специализациям врачей")
        # Разделяем множественные специализации
        spec_counts = df_reco[df_reco['recommended_food_list'].apply(len) > 0]['specialization_name'].value_counts().reset_index()
        spec_counts.columns = ['Специализация', 'Кол-во рекомендаций']
        
        fig_spec = px.pie(spec_counts, names='Специализация', values='Кол-во рекомендаций', 
                         hole=0.4, color_discrete_sequence=px.colors.qualitative.Set3)
        st.plotly_chart(fig_spec, use_container_width=True)

        # 3. Натуралка vs Промышленные корма
        st.subheader("🥩 Натуральное питание vs Промышленные корма")
        home_food_counts = df_reco['home_food'].value_counts().reset_index()
        home_food_counts.columns = ['Тип', 'Кол-во']
        home_food_counts['Тип'] = home_food_counts['Тип'].replace({'ИСТИНА': 'Натуралка', 'ЛОЖЬ': 'Промышленный', 'nan': 'Нет данных'})
        
        fig_home = px.pie(home_food_counts, names='Тип', values='Кол-во',
                         color_discrete_map={'Натуралка': '#e74c3c', 'Промышленный': '#3498db', 'Нет данных': '#95a5a6'})
        st.plotly_chart(fig_home, use_container_width=True)

        # 4. Текущие бренды (сухой корм)
        st.subheader("🥣 Чем кормят сейчас (Сухой корм)")
        dry_brand_counts = df_reco['dry_food_brand'].value_counts().head(10).reset_index()
        dry_brand_counts.columns = ['Бренд', 'Кол-во']
        fig_dry = px.bar(dry_brand_counts, x='Кол-во', y='Бренд', orientation='h',
                        color='Кол-во', color_continuous_scale='Reds')
        st.plotly_chart(fig_dry, use_container_width=True)

        # 5. Поиск по бренду
        st.subheader("🔍 Детальный поиск по брендам")
        search_brand = st.text_input("Введите название бренда (например, Royal Canin, Perfect Fit)", "")
        if search_brand:
            filtered_reco = reco_counts[reco_counts['Корм'].str.contains(search_brand, case=False)]
            st.dataframe(filtered_reco, use_container_width=True)

        st.info("💡 Анализ ноября показывает, что Royal Canin доминирует в лечебных диетах, особенно для мелких пород. Это отличная база для гипотезы H012 (Породный маркетинг).")

elif mode == "👥 Анализ сегментов (Users)":
    st.title("📊 Аналитика Televet: Сегментация и Retention")
    st.markdown("Инструмент для поиска 'идеального клиента' (ICP) и точек роста LTV.")

    # 1. Загрузка данных
    @st.cache_data
    def load_data(uploaded_file=None):
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file, sep=';', encoding='utf-8')
            except:
                df = pd.read_csv(uploaded_file, sep=';', encoding='cp1251')
        else:
            file_path = get_file_path("Televet user data для ИИ.csv")
            if not os.path.exists(file_path):
                st.error(f"Файл не найден по пути: {file_path}")
                return pd.DataFrame()
            try:
                df = pd.read_csv(file_path, sep=';', encoding='utf-8')
            except:
                df = pd.read_csv(file_path, sep=';', encoding='cp1251')
        
        # Базовая очистка
        if 'Консультаций' in df.columns:
            df['Консультаций'] = df['Консультаций'].fillna(0).astype(int)
        
        # Сегментация
        def get_segment(c):
            if c < 5: return '1. Low (<5)'
            elif 5 <= c < 10: return '2. Medium (5-10)'
            elif 10 <= c < 15: return '3. High (10-15)'
            else: return '4. Power Users (15+)'
        
        if 'Консультаций' in df.columns:
            df['Segment'] = df['Консультаций'].apply(get_segment)
        return df

    # 2. Боковая панель с фильтрами
    st.sidebar.header("📂 Данные")
    uploaded_file = st.sidebar.file_uploader("Загрузить свой CSV (разделитель ';')", type="csv")

    try:
        df = load_data(uploaded_file)

        if 'Segment' in df.columns:
            # 2. Боковая панель с фильтрами
            st.sidebar.header("🎯 Фильтры")
            segments = sorted(df['Segment'].unique())
            selected_segment = st.sidebar.multiselect("Выберите сегмент", options=segments, default=segments)
            
            cities = sorted(df['Город'].dropna().unique()) if 'Город' in df.columns else []
            selected_city = st.sidebar.multiselect("Выберите город", options=cities, default=[])

            df_filtered = df[df['Segment'].isin(selected_segment)]
            if selected_city:
                df_filtered = df_filtered[df_filtered['Город'].isin(selected_city)]

            # 3. Ключевые метрики (Верхний ряд)
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Юзеров в выборке", len(df_filtered))
            col2.metric("Ср. консультаций", round(df_filtered['Консультаций'].mean(), 2))
            col3.metric("Ср. питомцев", round(df_filtered['Питомцев'].mean(), 2))
            
            moscow_pct = len(df_filtered[df_filtered['Город'] == 'Москва']) / len(df_filtered) * 100 if ('Город' in df_filtered.columns and len(df_filtered) > 0) else 0
            col4.metric("Доля Москвы", f"{round(moscow_pct)}%")

            # 4. Визуализация
            col_left, col_right = st.columns(2)

            with col_left:
                st.subheader("📈 Распределение по сегментам")
                fig_seg = px.pie(df_filtered, names='Segment', hole=0.4, 
                                 color_discrete_sequence=px.colors.sequential.RdBu)
                st.plotly_chart(fig_seg, use_container_width=True)

            with col_right:
                st.subheader("🐕 Консультации vs Питомцы")
                fig_box = px.box(df_filtered, x='Segment', y='Питомцев', color='Segment', 
                                 title="Распределение кол-ва питомцев по сегментам")
                st.plotly_chart(fig_box, use_container_width=True)

            # 5. Породный анализ
            st.subheader("🦴 Топ-10 пород в выборке")
            breed_cols = [c for c in df.columns if 'Порода' in c]
            all_breeds_series = df_filtered[breed_cols].stack()
            if not all_breeds_series.empty:
                top_breeds = all_breeds_series.value_counts().head(10).reset_index()
                top_breeds.columns = ['Порода', 'Количество']

                fig_breeds = px.bar(top_breeds, x='Количество', y='Порода', orientation='h', 
                                    color='Количество', color_continuous_scale='Blues')
                st.plotly_chart(fig_breeds, use_container_width=True)
            else:
                st.write("Нет данных по породам для выбранных фильтров.")

            # 6. Доля собак и кошек
            st.subheader("🐱 vs 🐶 Соотношение питомцев")
            type_cols = [c for c in df.columns if 'Тип питомца' in c]
            all_types = df_filtered[type_cols].stack().value_counts().reset_index()
            all_types.columns = ['Тип', 'Кол-во']
            
            fig_types = px.pie(all_types, names='Тип', values='Кол-во', color_discrete_sequence=['#ff9999','#66b3ff','#99ff99','#ffcc99'])
            st.plotly_chart(fig_types, use_container_width=True)

            st.info("💡 Дашборд помогает подтвердить гипотезу: Владельцы нескольких животных (Multi-pet) и 'проблемных' пород (Бульдоги, Корги) — ядро нашего LTV.")
        else:
            st.warning("В файле отсутствуют данные для сегментации (колонка 'Консультаций').")

    except Exception as e:
        st.error(f"Ошибка при загрузке данных: {e}")

elif mode == "🩺 NPS Врачи (Doctors)":
    st.title("🩺 Анализ NPS и удовлетворенности врачей")
    st.markdown("Мониторинг лояльности врачей сервиса Телевет.")

    @st.cache_data
    def load_nps_data():
        file_path = get_file_path('NPS врачи.xlsx')
        try:
            if not os.path.exists(file_path):
                st.error(f"Файл не найден по пути: {file_path}")
                return None
            df = pd.read_excel(file_path)
            # Колонки в файле: ID, Время создания, Дата, Оценка, Проблемы
            df.columns = ['ID', 'Time', 'Date', 'Score', 'Problems']
            return df
        except Exception as e:
            st.error(f"Не удалось загрузить NPS врачи.xlsx: {e}")
            return None

    df_nps = load_nps_data()

    if df_nps is not None:
        # Расчет NPS
        def get_nps_cat(score):
            if score >= 9: return 'Promoter (9-10)'
            elif score >= 7: return 'Passive (7-8)'
            else: return 'Detractor (0-6)'

        df_nps['Category'] = df_nps['Score'].apply(get_nps_cat)
        
        counts = df_nps['Category'].value_counts()
        promoters = counts.get('Promoter (9-10)', 0)
        detractors = counts.get('Detractor (0-6)', 0)
        passives = counts.get('Passive (7-8)', 0)
        total = len(df_nps)
        
        nps_score = round(((promoters - detractors) / total) * 100) if total > 0 else 0

        # Метрики NPS
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Общий NPS", f"{nps_score}")
        m2.metric("Промоутеры", f"{round(promoters/total*100) if total > 0 else 0}%")
        m3.metric("Детракторы", f"{round(detractors/total*100) if total > 0 else 0}%")
        m4.metric("Всего ответов", total)

        # Визуализация
        c1, c2 = st.columns(2)
        
        with c1:
            st.subheader("Распределение оценок")
            fig_scores = px.histogram(df_nps, x='Score', nbins=11, range_x=[0, 10.5], 
                                      color_discrete_sequence=['#4CAF50'],
                                      labels={'Score': 'Оценка'})
            st.plotly_chart(fig_scores, use_container_width=True)
            
        with c2:
            st.subheader("Категории лояльности")
            fig_cats = px.pie(df_nps, names='Category', hole=0.4,
                             color_discrete_map={'Promoter (9-10)': '#2ecc71', 
                                                'Passive (7-8)': '#f1c40f', 
                                                'Detractor (0-6)': '#e74c3c'})
            st.plotly_chart(fig_cats, use_container_width=True)

        # Список проблем
        st.subheader("🔴 Что врачи просят исправить (Top Problems)")
        st.dataframe(df_nps[['Score', 'Problems']].sort_values(by='Score'), use_container_width=True)
        
        st.info("💡 Анализ NPS критически важен для Retention врачей. Высокий отток врачей напрямую влияет на время ожидания консультации.")
