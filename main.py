import pandas as pd
import matplotlib.pyplot as plt
from utils.draw_funcs import draw_bars_chart
from interactive_bars_chart import InteractiveBarsChart

raw_file = 'data_for_tests\data_from_moex\SBER_1_1770116125.parquet'
df = pd.read_parquet(raw_file)

ibc = InteractiveBarsChart(df)

# draw_bars_chart(df)
# plt.show()