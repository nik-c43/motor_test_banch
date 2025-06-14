import matplotlib.pyplot as plt
import numpy as np

from mpl_toolkits import axisartist
from mpl_toolkits.axes_grid1 import host_subplot
from mpl_toolkits.axes_grid1.axes_divider import Divider
import mpl_toolkits.axes_grid1.axes_size as Size
import pandas as pd



df = pd.read_csv("records.csv")
#compare different props whith one motor

unique_fild = df['motor'].unique()
print('motors in dataset:')
for index, val in np.ndenumerate(unique_fild):
    print(f"Индекс: {index}, Значение: {val}")
index = int(input("Enter index: "))
motor = unique_fild[index]
df_for_test = df[df["motor"] == motor]
unique_fild = df_for_test['prop name'].unique()
print(unique_fild[0])

n = len(unique_fild)
maxValues = df_for_test.max()
max_g = maxValues['thrust']
print(max_g)

d1 = [[] for x in range(n)]
count_len = df_for_test['prop name'].value_counts().get(unique_fild[0], 0)

prop_1 = np.zeros((2,count_len))

count = 0
df_t = df_for_test[df_for_test["prop name"] == unique_fild[0]]

for index, row in df_t.iterrows():
    if row.iloc[4] == unique_fild[0]:
        
        if count == 0: 
            count = index
        prop_1[0][index - count] = row.iloc[8]
        prop_1[1][index - count] = row.iloc[6]*row.iloc[7]

prop_2 = np.zeros((2,count_len))

count = 0

df_t = df_for_test[df_for_test["prop name"] == unique_fild[1]]
print(df_t)
for index, row in df_t.iterrows():
    if row.iloc[4] == unique_fild[1]:
        
        if count == 0: 
            count = index
        prop_2[0][index - count] = row.iloc[8]
        prop_2[1][index - count] = row.iloc[6]*row.iloc[7]

print(prop_1)
print(prop_2)

plt.plot(prop_1[0], prop_1[1], label = unique_fild[0])
plt.plot(prop_2[0], prop_2[1], label = unique_fild[1])
plt.show()
'''
print("Initial list:", d1)
for i in range(n):
    d1[i].append(unique_fild[i])
print(d1)
for index, val in df_for_test.iterrows():
    prop =  val.iloc[4]
    if prop == ''
'''    
#мне нужно н зависимостей мощности от тяги
#нужен список всех пропов(с параметрами) и н двумерных массивов
#тягя и потребление в сортированные пропов