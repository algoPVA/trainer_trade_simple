import matplotlib.pyplot as plt
import matplotlib as mpl

class TradingSimulator:
    def __init__(self, df, window_size=100):
        self.df = df
        self.window_size = window_size
        self.current_start = 0
        self.max_start = max(0, len(df) - window_size)
        
        # Торговые параметры
        self.commission = 0.00013  # 0.013% в десятичном виде
        self.position = None  # 'long', 'short' или None
        self.entry_price = 0
        self.entry_index = 0
        self.total_pnl_dirty = 0
        self.total_pnl = 0  # Суммарный P&L в пунктах
        self.total_commission = 0
        self.trades_count = 0
        self.open_pnl = 0  # Текущий P&L открытой позиции
        
        # История сделок
        self.trades_history = []
        
        # ОТКЛЮЧАЕМ СТАНДАРТНЫЕ ГОРЯЧИЕ КЛАВИШИ matplotlib
        mpl.rcParams['toolbar'] = 'None'  # Отключаем тулбар
        # Отключаем конкретные горячие клавиши
        mpl.rcParams['keymap.save'] = ''  # Отключаем 's' для сохранения
        mpl.rcParams['keymap.fullscreen'] = ''  # Отключаем 'f' для полноэкранного режима
        mpl.rcParams['keymap.home'] = ''  # Будем использовать свою реализацию
        mpl.rcParams['keymap.back'] = ''  # Отключаем стандартные
        mpl.rcParams['keymap.forward'] = ''
        
        # Создаем фигуру с отключенными стандартными горячими клавишами
        self.fig, (self.ax_price, self.ax_volume) = plt.subplots(2, 1, figsize=(14, 9),gridspec_kw={'height_ratios': [3, 1]})
        
        # Блокируем стандартное меню при правом клике
        self.fig.canvas.toolbar = None
        
        # Добавляем текстовую панель для информации
        self.info_text = self.fig.text(0.07, 0.3, '', fontsize=10, 
                                       verticalalignment='top',
                                       bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        # Подключаем обработку событий клавиатуры
        self.fig.canvas.mpl_connect('key_press_event', self.on_key_press)
        
        # Первоначальная отрисовка
        self.draw_chart()
        plt.tight_layout()
        
        # Показываем инструкцию в консоли
        self.print_instructions()
        plt.show()
    
    def print_instructions(self):
        """Печатает инструкции в консоль"""
        print("\n" + "=" * 60)
        print("ТОРГОВЫЙ СИМУЛЯТОР - ИНСТРУКЦИЯ")
        print("=" * 60)
        print("ГОРЯЧИЕ КЛАВИШИ:")
        print("  [A] - открыть ЛОНГ по close (русская [Ф])")
        print("  [S] - открыть ШОРТ по close (русская [Ы])")
        print("  [D] - закрыть позицию по close (русская [В])")
        print("  [R] - сбросить симулятор (русская [К])")
        print("\nНАВИГАЦИЯ:")
        print("  ← / →  - перемещение на 1 бар")
        print("  Ctrl+← / Ctrl+→ - перемещение на 10 баров")
        print("  Shift+← / Shift+→ - перемещение на 50 баров")
        print("  Home   - к началу данных")
        print("  End    - к концу данных")
        print("  ↑ / ↓  - изменить размер окна")
        print("  Space  - центрировать на текущей позиции")
        print("=" * 60 + "\n")
    
    def update_info_panel(self):
        """Обновляет информационную панель"""
        info = f"""
ТОРГОВЫЙ СИМУЛЯТОР
===================
Сделок: {self.trades_count}
Грязный P&L: {self.total_pnl_dirty:.2f} пунктов
Суммарный P&L: {self.total_pnl:.2f} пунктов
Общая комиссия: {self.total_commission:.4f}
Текущая позиция: {self.position if self.position else 'НЕТ'}
"""
        
        if self.position:
            # current_price = self.df.iloc[self.entry_index]['close'] if self.position == 'long' else self.df.iloc[self.entry_index]['close']
            info += f"Цена входа: {self.entry_price:.2f}\n"
            info += f"Текущий P&L: {self.open_pnl:.2f} пунктов\n"
            
            if self.position == 'long':
                info += f"Дирекция: ЛОНГ\n"
            else:
                info += f"Дирекция: ШОРТ\n"
        
        # info += f"\nУПРАВЛЕНИЕ:\n"
        # info += f"A - открыть лонг по close\n"
        # info += f"S - открыть шорт по close\n"
        # info += f"D - закрыть позицию по close\n"
        # info += f"←/→ - навигация по графику\n"
        # info += f"Ctrl+←/→ - быстрое перемещение (+10)\n"
        # info += f"Shift+←/→ - быстрое перемещение (+50)\n"
        # info += f"Home/End - в начало/конец\n"
        # info += f"Space - центрировать на позиции\n"
        # info += f"R - сброс симулятора\n"
        
        self.info_text.set_text(info)
    
    def open_position(self, direction):
        """Открытие позиции"""
        if self.position is not None:
            print(f"Уже есть открытая позиция {self.position}. Закройте сначала.")
            return
        
        current_index = self.current_start + self.window_size - 1
        if current_index >= len(self.df):
            current_index = len(self.df) - 1
        
        current_bar = self.df.iloc[current_index]
        entry_price = current_bar['close']
        
        # Рассчитываем комиссию
        commission_amount = entry_price * self.commission
        
        self.position = direction
        self.entry_price = entry_price
        self.entry_index = current_index
        self.total_commission += commission_amount
        
        print(f"Открыта {direction} позиция по цене {entry_price:.2f}, комиссия: {commission_amount:.4f}")
    
    def close_position(self):
        """Закрытие позиции"""
        if self.position is None:
            print("Нет открытой позиции для закрытия")
            return
        
        current_index = self.current_start + self.window_size - 1
        if current_index >= len(self.df):
            current_index = len(self.df) - 1
        
        current_bar = self.df.iloc[current_index]
        exit_price = current_bar['close']
        
        # Рассчитываем P&L
        if self.position == 'long':
            pnl = exit_price - self.entry_price
        else:  # short
            pnl = self.entry_price - exit_price
        
        # Учитываем комиссию при закрытии
        commission_amount = exit_price * self.commission
        total_commission_trade = (self.entry_price + exit_price) * self.commission
        
        # Итоговый P&L с учетом комиссий
        net_pnl = pnl - total_commission_trade
        
        # Обновляем 
        self.total_pnl_dirty += pnl
        self.total_pnl += net_pnl
        self.total_commission += commission_amount
        self.trades_count += 1
        
        # Сохраняем сделку в историю
        trade_info = {
            'entry_index': self.entry_index,
            'exit_index': current_index,
            'direction': self.position,
            'entry_price': self.entry_price,
            'exit_price': exit_price,
            'pnl': net_pnl,
            'pnl_dirty': pnl,
            'commission': total_commission_trade
        }
        self.trades_history.append(trade_info)
        
        print(f"Закрыта {self.position} позиция:")
        print(f"  Вход: {self.entry_price:.2f}, Выход: {exit_price:.2f}")
        print(f"  P&L: {pnl:.2f}, Комиссия: {total_commission_trade:.4f}")
        print(f"  Чистый P&L: {net_pnl:.2f}")
        
        # Сбрасываем позицию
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
        else:  # short
            self.open_pnl = self.entry_price - current_price
    
    def center_on_position(self):
        """Центрировать график на текущей позиции или конце"""
        if self.position is not None:
            # Центрируем на точке входа
            self.current_start = max(0, self.entry_index - self.window_size // 2)
        else:
            # Центрируем на конце
            self.current_start = max(0, len(self.df) - self.window_size)
        
        self.max_start = max(0, len(self.df) - self.window_size)
        self.current_start = min(self.current_start, self.max_start)
    
    def draw_chart(self):
        """Отрисовка графика"""
        # Очищаем оси
        self.ax_price.clear()
        self.ax_volume.clear()
        
        # Определяем диапазон данных для отображения
        end_idx = min(self.current_start + self.window_size, len(self.df))
        display_df = self.df.iloc[self.current_start:end_idx]
        
        # Разделяем данные по направлениям
        longs = display_df[display_df['direction'] == 1]
        shorts = display_df[display_df['direction'] != 1]
        
        tick_width = 0.3
        
        # Верхний график (цена)
        # Рисуем вертикальные линии (high-low)
        self.ax_price.vlines(longs.index, longs['low'], longs['high'], 
                            colors='#b7ea00', linewidth=1.5)
        self.ax_price.vlines(shorts.index, shorts['low'], shorts['high'], 
                            colors='#ff0013', linewidth=1.5)
        
        # Добавляем тики для open (слева)
        self.ax_price.hlines(longs['open'], 
                           longs.index - tick_width,
                           longs.index, 
                           colors='#b7ea00', linewidth=2)
        self.ax_price.hlines(shorts['open'], 
                           shorts.index - tick_width,
                           shorts.index, 
                           colors='#ff0013', linewidth=2)
        
        # Добавляем тики для close (справа)
        self.ax_price.hlines(longs['close'], 
                           longs.index, 
                           longs.index + tick_width,
                           colors='#b7ea00', linewidth=2)
        self.ax_price.hlines(shorts['close'], 
                           shorts.index, 
                           shorts.index + tick_width,
                           colors='#ff0013', linewidth=2)
        
        # Отображаем линию цены входа, если есть открытая позиция
        if self.position is not None:
            # Вычисляем текущий P&L
            self.calculate_open_pnl()
            
            # Рисуем горизонтальную линию цены входа
            line_color = '#00FF00' if self.position == 'long' else '#FF00FF'
            self.ax_price.axhline(y=self.entry_price, color=line_color, 
                                 linestyle='--', linewidth=2, alpha=0.7,
                                 label=f'{self.position.upper()} @ {self.entry_price:.2f}')
            
            # Показываем текущий P&L на графике
            current_index = self.current_start + self.window_size - 1
            if current_index < len(self.df):
                # current_price = self.df.iloc[current_index]['close']
                pnl_text = f'{self.open_pnl:+.2f}'
                text_color = 'green' if self.open_pnl >= 0 else 'red'
                
                # Добавляем текст с P&L
                self.ax_price.text(0.02, 0.98, f'P&L: {pnl_text}', 
                                  transform=self.ax_price.transAxes,
                                  fontsize=10, color=text_color,
                                  verticalalignment='top',
                                  bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            
            # Добавляем маркер точки входа
            entry_x = self.entry_index
            if self.current_start <= entry_x < end_idx:
                marker = '^' if self.position == 'long' else 'v'
                marker_color = 'green' if self.position == 'long' else 'red'
                self.ax_price.plot(entry_x, self.entry_price, marker, 
                                  color=marker_color, markersize=10,
                                  label='Entry Point')
        
        # Отображаем закрытые сделки на графике
        for trade in self.trades_history:
            entry_x = trade['entry_index']
            exit_x = trade['exit_index']
            
            # Показываем только если сделка в текущем окне
            if (self.current_start <= entry_x < end_idx) or (self.current_start <= exit_x < end_idx):
                # Линия от входа к выходу
                line_color = 'green' if trade['pnl'] >= 0 else 'red'
                # line_style = '-' if trade['direction'] == 'long' else '--'
                
                # Рисуем стрелку для сделки
                arrow_x = exit_x if exit_x >= self.current_start else self.current_start
                arrow_y = trade['exit_price']
                
                self.ax_price.annotate('', 
                    xy=(arrow_x, arrow_y),
                    xytext=(entry_x, trade['entry_price']),
                    arrowprops=dict(arrowstyle='->', color=line_color, lw=1.5, alpha=0.6))
                
                # Добавляем текст с P&L сделки
                mid_x = (entry_x + min(exit_x, end_idx-1)) / 2
                mid_y = (trade['entry_price'] + trade['exit_price']) / 2
                self.ax_price.text(mid_x, mid_y, f'{trade["pnl"]:+.2f}', 
                                  fontsize=8, color=line_color,
                                  bbox=dict(boxstyle='round', facecolor='white', alpha=0.7))
        
        # Настройки верхнего графика
        self.ax_price.set_title(f'Торговый симулятор | Бары {self.current_start+1}-{end_idx} из {len(self.df)}')
        self.ax_price.set_ylabel('Цена')
        self.ax_price.grid(True, alpha=0.3)
        if self.position is not None:
            self.ax_price.legend(loc='upper left')
        
        # Нижний график (объем)
        self.ax_volume.vlines(longs.index, 0, longs['volume'], 
                             colors='#b7ea00', linewidth=1.5)
        self.ax_volume.vlines(shorts.index, 0, shorts['volume'], 
                             colors='#ff0013', linewidth=1.5)
        
        # Настройки нижнего графика
        self.ax_volume.set_xlabel('Индекс бара')
        self.ax_volume.set_ylabel('Объем')
        self.ax_volume.grid(True, alpha=0.3)
        
        # Обновляем информационную панель
        self.update_info_panel()
        
        # Автомасштабирование
        self.ax_price.autoscale_view()
        self.ax_volume.autoscale_view()
        
        # Перерисовываем холст
        self.fig.canvas.draw()
    
    def reset_simulator(self):
        """Сброс симулятора"""
        self.position = None
        self.entry_price = 0
        self.entry_index = 0
        self.total_pnl = 0
        self.total_commission = 0
        self.trades_count = 0
        self.open_pnl = 0
        self.trades_history = []
        print("Симулятор сброшен!")
    
    def on_key_press(self, event):
        """Обработка нажатий клавиш"""
        old_start = self.current_start
        
        # Навигация по графику
        if event.key == 'right':
            self.current_start = min(self.current_start + 1, self.max_start)
        elif event.key == 'left':
            self.current_start = max(self.current_start - 1, 0)
        elif event.key == 'ctrl+right':
            # Ускоренная прокрутка: +10 баров
            self.current_start = min(self.current_start + 10, self.max_start)
        elif event.key == 'ctrl+left':
            # Ускоренная прокрутка: -10 баров
            self.current_start = max(self.current_start - 10, 0)
        elif event.key == 'shift+right':
            # Супер-ускоренная прокрутка: +50 баров
            self.current_start = min(self.current_start + 50, self.max_start)
        elif event.key == 'shift+left':
            # Супер-ускоренная прокрутка: -50 баров
            self.current_start = max(self.current_start - 50, 0)
        elif event.key == 'home':
            self.current_start = 0
        elif event.key == 'end':
            self.current_start = self.max_start
        elif event.key == 'up':
            self.window_size = min(self.window_size + 10, 300)
            self.max_start = max(0, len(self.df) - self.window_size)
            self.current_start = min(self.current_start, self.max_start)
        elif event.key == 'down':
            self.window_size = max(self.window_size - 10, 50)
            self.max_start = max(0, len(self.df) - self.window_size)
            self.current_start = min(self.current_start, self.max_start)
        elif event.key == ' ':
            self.center_on_position()
        
        # Торговые операции (ВАШИ ОРИГИНАЛЬНЫЕ КЛАВИШИ!)
        elif event.key == 'a' or event.key == 'ф':  # Лонг
            self.open_position('long')
        elif event.key == 's' or event.key == 'ы':  # Шорт
            self.open_position('short')
        elif event.key == 'd' or event.key == 'в':  # Close
            self.close_position()
        elif event.key == 'r' or event.key == 'к':  # Reset
            self.reset_simulator()
        
        # Если позиция или старт изменились - перерисовываем
        redraw_keys = ['a', 's', 'd', 'r', 'ф', 'ы', 'в', 'к', ' ',
                      'left', 'right', 'ctrl+left', 'ctrl+right', 
                      'shift+left', 'shift+right', 'home', 'end', 'up', 'down']
        
        if old_start != self.current_start or event.key in redraw_keys:
            self.draw_chart()

# Функция для быстрого запуска
def start_trading_simulator(df, window_size=150):
    """
    Запускает интерактивный торговый симулятор
    
    Параметры:
    df - DataFrame с данными
    window_size - количество баров в окне
    
    Управление:
    A - открыть лонг по цене close текущего бара
    S - открыть шорт по цене close текущего бара  
    D - закрыть позицию по цене close текущего бара
    R - сбросить симулятор
    ←/→ - навигация по графику
    Ctrl+←/Ctrl+→ - быстрое перемещение (+10 баров)
    Shift+←/Shift+→ - супер-быстрое перемещение (+50 баров)
    Home/End - в начало/конец
    Space - центрировать на текущей позиции
    """
    print("=" * 60)
    print("ТОРГОВЫЙ СИМУЛЯТОР")
    print("=" * 60)
    print("ГОРЯЧИЕ КЛАВИШИ:")
    print("A - открыть лонг по close")
    print("S - открыть шорт по close")
    print("D - закрыть позицию по close")
    print("R - сбросить симулятор")
    print("\nНАВИГАЦИЯ:")
    print("← → - перемещение на 1 бар")
    print("Ctrl+←/→ - перемещение на 10 баров")
    print("Shift+←/→ - перемещение на 50 баров")
    print("Home - к началу данных")
    print("End - к концу данных")
    print("Space - центрировать на позиции")
    print("=" * 60)
    
    simulator = TradingSimulator(df, window_size)
    return simulator

# Пример использования
if __name__ == "__main__":
    # Создаем тестовые данные, если нужно протестировать
    
    import pandas as pd
    raw_file = 'data_for_tests\data_from_moex\GMKN_1_1770123005.parquet'
    df = pd.read_parquet(raw_file)
    # start = 200
    # df = df.iloc[start:]
    # Запускаем симулятор
    simulator = start_trading_simulator(df, window_size=100)