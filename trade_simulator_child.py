import matplotlib.pyplot as plt
import matplotlib as mpl
import pandas as pd
import numpy as np

# TODO
class TradingSimulator:
    def __init__(self, df, window_size=100, aggregate_to_minutes=5):
        """
        Инициализация торгового симулятора
        
        Параметры:
        df - DataFrame с 1-минутными свечами
        window_size - количество отображаемых агрегированных свечей
        aggregate_to_minutes - в какой таймфрейм агрегировать (5, 15, 60 и т.д.)
        """
        self.original_df = df.copy()
        self.aggregate_to_minutes = aggregate_to_minutes
        self.group_size = aggregate_to_minutes  # 5 минутных свечей = 1 пятиминутная
        
        # Создаем агрегированные данные (только полные свечи)
        self.df = self.create_initial_aggregated_data()
        
        # Для динамической агрегации последней свечи
        self.current_minute_index = len(self.original_df) - (len(self.original_df) % self.group_size)
        self.current_agg_candle = None
        self.agg_candle_count = 0
        
        # Создаем текущую формирующуюся свечу из оставшихся минутных
        self.init_current_candle()
        
        # Начинаем с последних window_size свечей
        self.window_size = window_size
        self.current_start = max(0, len(self.df) - window_size)
        self.max_start = max(0, len(self.df) - window_size)
        
        # Торговые параметры
        self.commission = 0.00013
        self.position = None
        self.entry_price = 0
        self.entry_index = 0
        self.total_pnl = 0
        self.total_commission = 0
        self.trades_count = 0
        self.open_pnl = 0
        self.trades_history = []
        
        # ОТКЛЮЧАЕМ СТАНДАРТНЫЕ ГОРЯЧИЕ КЛАВИШИ matplotlib
        mpl.rcParams['toolbar'] = 'None'
        mpl.rcParams['keymap.save'] = ''
        mpl.rcParams['keymap.fullscreen'] = ''
        mpl.rcParams['keymap.home'] = ''
        mpl.rcParams['keymap.back'] = ''
        mpl.rcParams['keymap.forward'] = ''
        
        # Создаем фигуру
        self.fig, (self.ax_price, self.ax_volume) = plt.subplots(
            2, 1, 
            figsize=(14, 9),
            gridspec_kw={'height_ratios': [3, 1], 'hspace': 0.25}
        )
        
        self.fig.canvas.toolbar = None
        
        # Подключаем обработку событий клавиатуры
        self.fig.canvas.mpl_connect('key_press_event', self.on_key_press)
        
        # Первоначальная отрисовка
        self.draw_chart()
        plt.show()
    
    def create_initial_aggregated_data(self):
        """Создает начальные агрегированные данные из полных групп"""
        # Агрегируем все полные группы минутных свечей
        num_full_groups = len(self.original_df) // self.group_size
        aggregated_data = []
        
        for i in range(num_full_groups):
            start_idx = i * self.group_size
            end_idx = start_idx + self.group_size
            minute_candles = self.original_df.iloc[start_idx:end_idx]
            
            agg_candle = {
                'open': minute_candles.iloc[0]['open'],
                'high': minute_candles['high'].max(),
                'low': minute_candles['low'].min(),
                'close': minute_candles.iloc[-1]['close'],
                'volume': minute_candles['volume'].sum()
            }
            
            if 'direction' in minute_candles.columns:
                agg_candle['direction'] = minute_candles.iloc[-1]['direction']
            
            aggregated_data.append(agg_candle)
        
        df_agg = pd.DataFrame(aggregated_data)
        print(f"Создано {len(df_agg)} полных {self.aggregate_to_minutes}-минутных свечей")
        return df_agg
    
    def init_current_candle(self):
        """Инициализирует текущую формирующуюся свечу из оставшихся минутных"""
        remaining = len(self.original_df) % self.group_size
        
        if remaining > 0:
            start_idx = self.current_minute_index
            minute_candles = self.original_df.iloc[start_idx:]
            
            self.current_agg_candle = {
                'open': minute_candles.iloc[0]['open'],
                'high': minute_candles['high'].max(),
                'low': minute_candles['low'].min(),
                'close': minute_candles.iloc[-1]['close'],
                'volume': minute_candles['volume'].sum()
            }
            
            if 'direction' in minute_candles.columns:
                self.current_agg_candle['direction'] = minute_candles.iloc[-1]['direction']
            
            self.agg_candle_count = remaining
            print(f"Начальная формирующаяся свеча: {self.agg_candle_count}/{self.group_size}")
        else:
            self.current_agg_candle = None
            self.agg_candle_count = 0
    
    def update_current_candle(self):
        """Обновляет текущую формирующуюся свечу следующей минутной свечой"""
        if self.current_minute_index >= len(self.original_df):
            return False
        
        # Берем следующую минутную свечу
        minute_candle = self.original_df.iloc[self.current_minute_index]
        self.current_minute_index += 1
        
        if self.current_agg_candle is None:
            # Начинаем новую свечу
            self.current_agg_candle = {
                'open': minute_candle['open'],
                'high': minute_candle['high'],
                'low': minute_candle['low'],
                'close': minute_candle['close'],
                'volume': minute_candle['volume']
            }
            
            if 'direction' in minute_candle:
                self.current_agg_candle['direction'] = minute_candle['direction']
            
            self.agg_candle_count = 1
        else:
            # Обновляем существующую свечу
            self.current_agg_candle['high'] = max(self.current_agg_candle['high'], minute_candle['high'])
            self.current_agg_candle['low'] = min(self.current_agg_candle['low'], minute_candle['low'])
            self.current_agg_candle['close'] = minute_candle['close']
            self.current_agg_candle['volume'] += minute_candle['volume']
            
            if 'direction' in minute_candle and 'direction' in self.current_agg_candle:
                self.current_agg_candle['direction'] = minute_candle['direction']
            
            self.agg_candle_count += 1
        
        # Если свеча собралась - финализируем
        if self.agg_candle_count >= self.group_size:
            self.finalize_current_candle()
            return True
        
        return False
    
    def finalize_current_candle(self):
        """Завершает текущую агрегированную свечу и добавляет в DataFrame"""
        if self.current_agg_candle is None:
            return
        
        # Заменяем последнюю свечу или добавляем новую
        if len(self.df) > 0 and self.agg_candle_count == self.group_size:
            # Заменяем последнюю свечу
            self.df.iloc[-1] = self.current_agg_candle
            candle_num = len(self.df)
        else:
            # Добавляем новую свечу
            self.df.loc[len(self.df)] = self.current_agg_candle
            candle_num = len(self.df)
        
        print(f"Свеча #{candle_num} обновлена: "
              f"O={self.current_agg_candle['open']:.2f}, "
              f"H={self.current_agg_candle['high']:.2f}, "
              f"L={self.current_agg_candle['low']:.2f}, "
              f"C={self.current_agg_candle['close']:.2f}")
        
        # Сбрасываем для следующей свечи
        self.current_agg_candle = None
        self.agg_candle_count = 0
        
        # Обновляем max_start для навигации
        self.max_start = max(0, len(self.df) - self.window_size)
    
    def move_forward(self):
        """Сдвиг вперед - обновляет текущую свечу или переходит к следующей"""
        if self.current_minute_index >= len(self.original_df):
            print("Достигнут конец данных")
            return False
        
        # Обновляем текущую свечу
        candle_completed = self.update_current_candle()
        
        # Если свеча завершилась, центрируем на ней
        if candle_completed and self.current_start < self.max_start:
            self.current_start = min(self.max_start, self.current_start + 1)
        
        return True
    
    def move_backward(self):
        """Сдвиг назад - возвращается к предыдущему состоянию"""
        if self.current_minute_index <= 0:
            print("Достигнуто начало данных")
            return False
        
        # Уменьшаем индекс минутных свечей
        self.current_minute_index -= 1
        
        # Нужно пересчитать текущую свечу
        # Для простоты: перезагружаем все с начала
        self.reload_current_state()
        
        return True
    
    def reload_current_state(self):
        """Перезагружает текущее состояние"""
        # Пересоздаем агрегированные данные до current_minute_index
        num_full_groups = self.current_minute_index // self.group_size
        aggregated_data = []
        
        for i in range(num_full_groups):
            start_idx = i * self.group_size
            end_idx = start_idx + self.group_size
            minute_candles = self.original_df.iloc[start_idx:end_idx]
            
            agg_candle = {
                'open': minute_candles.iloc[0]['open'],
                'high': minute_candles['high'].max(),
                'low': minute_candles['low'].min(),
                'close': minute_candles.iloc[-1]['close'],
                'volume': minute_candles['volume'].sum()
            }
            
            if 'direction' in minute_candles.columns:
                agg_candle['direction'] = minute_candles.iloc[-1]['direction']
            
            aggregated_data.append(agg_candle)
        
        self.df = pd.DataFrame(aggregated_data)
        
        # Обновляем текущую формирующуюся свечу
        self.init_current_candle()
        
        # Обновляем max_start
        self.max_start = max(0, len(self.df) - self.window_size)
        
    def draw_chart(self):
        """Отрисовка графика"""
        # Очищаем оси
        self.ax_price.clear()
        self.ax_volume.clear()
        
        # Определяем диапазон данных для отображения
        end_idx = min(self.current_start + self.window_size, len(self.df))
        display_df = self.df.iloc[self.current_start:end_idx]
        
        # Разделяем данные по направлениям
        if 'direction' in display_df.columns:
            longs = display_df[display_df['direction'] == 1]
            shorts = display_df[display_df['direction'] != 1]
        else:
            longs = pd.DataFrame(columns=display_df.columns)
            shorts = display_df.copy()
        
        tick_width = 0.3
        
        # Верхний график (цена)
        if not longs.empty:
            self.ax_price.vlines(longs.index, longs['low'], longs['high'], 
                                colors='#b7ea00', linewidth=1.5)
        if not shorts.empty:
            self.ax_price.vlines(shorts.index, shorts['low'], shorts['high'], 
                                colors='#ff0013', linewidth=1.5)
        
        # Добавляем тики для open (слева)
        if not longs.empty:
            self.ax_price.hlines(longs['open'], 
                               longs.index - tick_width,
                               longs.index, 
                               colors='#b7ea00', linewidth=2)
        if not shorts.empty:
            self.ax_price.hlines(shorts['open'], 
                               shorts.index - tick_width,
                               shorts.index, 
                               colors='#ff0013', linewidth=2)
        
        # Добавляем тики для close (справа)
        if not longs.empty:
            self.ax_price.hlines(longs['close'], 
                               longs.index, 
                               longs.index + tick_width,
                               colors='#b7ea00', linewidth=2)
        if not shorts.empty:
            self.ax_price.hlines(shorts['close'], 
                               shorts.index, 
                               shorts.index + tick_width,
                               colors='#ff0013', linewidth=2)
        
        # Отображаем линию цены входа
        if self.position is not None:
            self.calculate_open_pnl()
            
            line_color = '#00FF00' if self.position == 'long' else '#FF00FF'
            self.ax_price.axhline(y=self.entry_price, color=line_color, 
                                 linestyle='--', linewidth=2, alpha=0.7,
                                 label=f'{self.position.upper()} @ {self.entry_price:.2f}')
            
            # Добавляем маркер точки входа
            entry_x = self.entry_index
            if self.current_start <= entry_x < end_idx:
                marker = '^' if self.position == 'long' else 'v'
                marker_color = 'green' if self.position == 'long' else 'red'
                self.ax_price.plot(entry_x, self.entry_price, marker, 
                                  color=marker_color, markersize=10)
        
        # Настройки верхнего графика
        progress = f" ({self.agg_candle_count}/{self.group_size})" if self.current_agg_candle else ""
        title = f'Торговый симулятор | {self.aggregate_to_minutes}мин | Бары {self.current_start+1}-{end_idx} из {len(self.df)}{progress}'
        self.ax_price.set_title(title)
        self.ax_price.set_ylabel('Цена')
        self.ax_price.grid(True, alpha=0.3)
        
        # Нижний график (объем)
        if not longs.empty:
            self.ax_volume.vlines(longs.index, 0, longs['volume'], 
                                 colors='#b7ea00', linewidth=1.5)
        if not shorts.empty:
            self.ax_volume.vlines(shorts.index, 0, shorts['volume'], 
                                 colors='#ff0013', linewidth=1.5)
        
        # Настройки нижнего графика
        self.ax_volume.set_xlabel('Индекс бара')
        self.ax_volume.set_ylabel('Объем')
        self.ax_volume.grid(True, alpha=0.3)
        
        # Перерисовываем холст
        self.fig.canvas.draw()
    
    def open_position(self, direction):
        """Открытие позиции"""
        if self.position is not None:
            print(f"Уже есть открытая позиция {self.position}")
            return
        
        current_index = self.current_start + self.window_size - 1
        if current_index >= len(self.df):
            current_index = len(self.df) - 1
        
        current_bar = self.df.iloc[current_index]
        entry_price = current_bar['close']
        
        commission_amount = entry_price * self.commission
        
        self.position = direction
        self.entry_price = entry_price
        self.entry_index = current_index
        self.total_commission += commission_amount
        
        print(f"Открыта {direction} позиция по цене {entry_price:.2f}")
    
    def close_position(self):
        """Закрытие позиции"""
        if self.position is None:
            print("Нет открытой позиции")
            return
        
        current_index = self.current_start + self.window_size - 1
        if current_index >= len(self.df):
            current_index = len(self.df) - 1
        
        current_bar = self.df.iloc[current_index]
        exit_price = current_bar['close']
        
        if self.position == 'long':
            pnl = exit_price - self.entry_price
        else:
            pnl = self.entry_price - exit_price
        
        commission_amount = exit_price * self.commission
        total_commission_trade = (self.entry_price + exit_price) * self.commission
        
        net_pnl = pnl - total_commission_trade
        
        self.total_pnl += net_pnl
        self.total_commission += commission_amount
        self.trades_count += 1
        
        trade_info = {
            'entry_index': self.entry_index,
            'exit_index': current_index,
            'direction': self.position,
            'entry_price': self.entry_price,
            'exit_price': exit_price,
            'pnl': net_pnl,
            'commission': total_commission_trade
        }
        self.trades_history.append(trade_info)
        
        print(f"Закрыта {self.position} позиция: P&L = {net_pnl:.2f}")
        
        self.position = None
        self.entry_price = 0
        self.open_pnl = 0
    
    def calculate_open_pnl(self):
        """Расчет текущего P&L открытой позиции"""
        if self.position is None:
            self.open_pnl = 0
            return
        
        current_index = self.current_start + self.window_size - 1
        if current_index >= len(self.df):
            current_index = len(self.df) - 1
        
        current_price = self.df.iloc[current_index]['close']
        
        if self.position == 'long':
            self.open_pnl = current_price - self.entry_price
        else:
            self.open_pnl = self.entry_price - current_price
    
    def on_key_press(self, event):
        """Обработка нажатий клавиш"""
        # Навигация по графику
        if event.key == 'right':
            self.move_forward()
            self.draw_chart()
        elif event.key == 'left':
            self.move_backward()
            self.draw_chart()
        elif event.key == 'home':
            self.current_start = 0
            self.draw_chart()
        elif event.key == 'end':
            self.current_start = self.max_start
            self.draw_chart()
        elif event.key == 'up':
            self.window_size = min(self.window_size + 10, 300)
            self.max_start = max(0, len(self.df) - self.window_size)
            self.current_start = min(self.current_start, self.max_start)
            self.draw_chart()
        elif event.key == 'down':
            self.window_size = max(self.window_size - 10, 50)
            self.max_start = max(0, len(self.df) - self.window_size)
            self.current_start = min(self.current_start, self.max_start)
            self.draw_chart()
        
        # Торговые операции
        elif event.key == 'a' or event.key == 'ф':
            self.open_position('long')
            self.draw_chart()
        elif event.key == 's' or event.key == 'ы':
            self.open_position('short')
            self.draw_chart()
        elif event.key == 'd' or event.key == 'в':
            self.close_position()
            self.draw_chart()


# Функция для быстрого запуска
def start_trading_simulator(df, window_size=100, aggregate_to_minutes=5):
    """
    Запускает интерактивный торговый симулятор
    
    Параметры:
    df - DataFrame с 1-минутными свечами
    window_size - количество отображаемых агрегированных свечей
    aggregate_to_minutes - в какой таймфрейм агрегировать
    """
    print("=" * 60)
    print("ТОРГОВЫЙ СИМУЛЯТОР")
    print("=" * 60)
    print("УПРАВЛЕНИЕ:")
    print("→ - следующая минутная свеча (обновляет текущую 5-минутную)")
    print("← - предыдущее состояние")
    print("A - открыть лонг по close")
    print("S - открыть шорт по close")
    print("D - закрыть позицию по close")
    print("Home/End - в начало/конец")
    print("↑/↓ - изменить размер окна")
    print("=" * 60)
    
    simulator = TradingSimulator(df, window_size=window_size, aggregate_to_minutes=aggregate_to_minutes)
    return simulator


# Пример использования
if __name__ == "__main__":
    import pandas as pd
    
    # Загружаем данные
    raw_file = 'data_for_tests\data_from_moex\AFKS_1_1770122998.parquet'
    df = pd.read_parquet(raw_file)
    
    # Запускаем симулятор
    simulator = start_trading_simulator(df, window_size=100, aggregate_to_minutes=5)