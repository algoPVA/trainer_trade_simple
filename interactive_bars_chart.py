import matplotlib.pyplot as plt
import numpy as np

class InteractiveBarsChart:
    def __init__(self, df, window_size=100):
        self.df = df
        self.window_size = window_size
        self.current_start = 0
        self.max_start = max(0, len(df) - window_size)
        
        # Создаем фигуру
        self.fig, (self.ax_price, self.ax_volume) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Подключаем обработку событий клавиатуры
        self.fig.canvas.mpl_connect('key_press_event', self.on_key_press)
        
        # Первоначальная отрисовка
        self.draw_chart()
        plt.tight_layout()
        plt.show()
    
    def draw_chart(self):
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
        
        # Настройки верхнего графика
        self.ax_price.set_title(f'Бары {self.current_start+1}-{end_idx} из {len(self.df)}')
        self.ax_price.set_ylabel('Цена')
        self.ax_price.grid(True, alpha=0.3)
        
        # Нижний график (объем)
        self.ax_volume.vlines(longs.index, 0, longs['volume'], 
                             colors='#b7ea00', linewidth=1.5)
        self.ax_volume.vlines(shorts.index, 0, shorts['volume'], 
                             colors='#ff0013', linewidth=1.5)
        
        # Настройки нижнего графика
        self.ax_volume.set_xlabel('Индекс бара')
        self.ax_volume.set_ylabel('Объем')
        self.ax_volume.grid(True, alpha=0.3)
        
        # Обновляем заголовок с инструкциями
        self.fig.suptitle('Используйте ← → для навигации, Home/End для перехода к началу/концу', 
                         fontsize=10, y=0.02)
        
        # Автомасштабирование
        self.ax_price.autoscale_view()
        self.ax_volume.autoscale_view()
        
        # Перерисовываем холст
        self.fig.canvas.draw()
    
    def on_key_press(self, event):
        """Обработка нажатий клавиш"""
        old_start = self.current_start
        
        if event.key == 'right' or event.key == 'pageup':
            # Вправо или PageUp - вперед
            self.current_start = min(self.current_start + 1, self.max_start)
        elif event.key == 'left' or event.key == 'pagedown':
            # Влево или PageDown - назад
            self.current_start = max(self.current_start - 1, 0)
        elif event.key == 'home':
            # Home - в начало
            self.current_start = 0
        elif event.key == 'end':
            # End - в конец
            self.current_start = self.max_start
        elif event.key == 'up':
            # Up - увеличить окно (до максимума 300)
            self.window_size = min(self.window_size + 10, 300)
            self.max_start = max(0, len(self.df) - self.window_size)
        elif event.key == 'down':
            # Down - уменьшить окно (минимум 50)
            self.window_size = max(self.window_size - 10, 50)
            self.max_start = max(0, len(self.df) - self.window_size)
        
        # Если позиция изменилась - перерисовываем
        if old_start != self.current_start:
            self.draw_chart()