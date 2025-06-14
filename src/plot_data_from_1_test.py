# Import necessary packages
import csv

import matplotlib.pyplot as plt
import numpy as np

from mpl_toolkits import axisartist
from mpl_toolkits.axes_grid1 import host_subplot
from mpl_toolkits.axes_grid1.axes_divider import Divider
import mpl_toolkits.axes_grid1.axes_size as Size
import pandas as pd

#prop and motor params
prop_size = 2.5
prop = "GEMFAN D63" 
prop_pitch = 3.0
esc = "JHEMCU EM40A 4in1 ESC"
motor = "Happymodel EX1204 6500KV 2-4S "
'''
# Create some mock data
data = np.array([[10,0.09,11.96,4.98,28,5833],
                    [20,0.37,11.96,17.64,30,11066],
                    [30,0.84,11.91,32.58,32,15366],
                    [40,1.50,11.76,50.03,35,19000],
                    [50,2.39,11.71,68.65,40,22166],
                    [60,3.51,11.71,68.65,40,25100],
                    [70,4.54,11.59,107.73,54,27866],
                    [80,5.90,11.32,125.73,64,30066],
                    [90,7.39,11.32,142.07,75,32000],
                    [95,8.14,11.25,147.14,87,32566],
                    [100,8.99,11.3,153.45,98,33400]])
'''


# reading csv file 

df = pd.read_csv("records.csv")

unique_fild = df['motor'].unique()
print('motors in dataset:')
for index, val in np.ndenumerate(unique_fild):
    print(f"Индекс: {index}, Значение: {val}")
index = int(input("Enter index: "))
motor = unique_fild[index]
df = df[df["motor"] == motor]

unique_fild = df['prop name'].unique()
print('props in dataset:')
for index, val in np.ndenumerate(unique_fild):
    print(f"Индекс: {index}, Значение: {val}")
index = int(input("Enter index: "))
prop = unique_fild[index]
df = df[df["prop name"] == prop]

unique_fild = df['prop size'].unique()
print('prop size in dataset:')
for index, val in np.ndenumerate(unique_fild):
    print(f"Индекс: {index}, Значение: {val}")
index = int(input("Enter index: "))
prop_size = unique_fild[index]
df = df[df["prop size"] == prop_size]
'''
rows = df[df['motor'] == 'F80 PRO 3-6S Fpv Racing Drone Motor KV2500']
rows = rows[rows['prop size'] == 6]
'''
r, cols = (len(df.index), 6)  #get number of rows from df - len(df.index)
data = np.array(range(r*cols), float).reshape((r, cols))
start_index = df.index[0]
for index, row in df.iterrows():
    data[index - start_index][0] = row.iloc[5]
    data[index - start_index][1] = row.iloc[6]
    data[index - start_index][2] = row.iloc[7]
    data[index - start_index][3] = row.iloc[8]
    data[index - start_index][4] = row.iloc[9]
    data[index - start_index][5] = row.iloc[10]
print(data)


throttle = data[:,0]
current = data[:,1]
voltage = data[:,2]
thrust = data[:,3]
temp = data[:,4]
rpm = data[:,5]

power = [float(c)*float(v) for c,v in zip(current, voltage)]
efficiency = [float(g) / float(w) for g,w in zip(thrust, power)]

#print(current)
#will print eff, temp, power, rpm
z = np.polyfit(power, efficiency, 2)
p = np.poly1d(z)
interEff = p(power)
z = np.polyfit(power, temp, 2)
p = np.poly1d(z)
interTemp = p(power)
z = np.polyfit(power, rpm, 2)
p = np.poly1d(z)
interRpm = p(power)
z = np.polyfit(power, thrust, 2)
p = np.poly1d(z)
interThrust = p(power)

#fig, (host, ax1) = plt.subplots(2, 1, figsize=(9, 5))

fig = plt.figure(figsize=(12, 7))
# Sizes are in inches.
rect = (0.1, 0.1, 0.8, 0.8)

# The rect parameter will actually be ignored and overridden by axes_locator.
ax1 = fig.add_axes([1,1,1,1])
host = host_subplot(111, axes_class=axisartist.Axes, figure= fig) #power

horiz = [Size.AxesX(ax1), Size.Fixed(1.), Size.AxesX(host)]
vert = [Size.AxesY(ax1), Size.Fixed(1.), Size.AxesY(host)]

divider = Divider(fig, rect, horiz, vert, aspect=False)

ax1.set_axes_locator(divider.new_locator(nx=0, ny=0))
host.set_axes_locator(divider.new_locator(nx=0, ny=2))
ax1.set_ylabel('Power, W')
ax1.set_xlabel("Throtell, %")
ax1.plot(throttle,power)

par1 = host.twinx() #thrust
par2 = host.twinx() #rpm
par3 = host.twinx() #eff

par2.axis["right"] = par2.new_fixed_axis(loc="right", offset=(120, 0))
par3.axis["right"] = par3.new_fixed_axis(loc="right", offset=(60, 0))

par1.axis["right"].toggle(all=True)
par2.axis["right"].toggle(all=True)
par3.axis["right"].toggle(all=True)

p1, = host.plot(power, interThrust, label="Thrust, g")
p2, = par1.plot(power, interRpm, label="RPM")
p3, = par2.plot(power, interEff, label="Efficiency")
p4, = par3.plot(power, interTemp, label="Temperature, °C")

host.set(xlim=(power[0], power[-1]), ylim=(0, thrust[-1]), xlabel="Power, W", ylabel="Thrust, g")
par1.set(ylim=(0, rpm[-1]), ylabel="RPM")
par2.set(ylim=(0, np.max(efficiency)+1), ylabel="Efficiency")
par3.set(ylim=(0, 100), ylabel="Temperature, °C")

host.legend(loc ='lower right')

c0 = p1.get_color()
c1 = p2.get_color()
c2 = p3.get_color()
c3 = p4.get_color()

host.axis["left"].label.set_color(c0)
par1.axis["right"].label.set_color(c1)
par2.axis["right"].label.set_color(c2)
par3.axis["right"].label.set_color(c3)

host.scatter(power, thrust, c = c0)
par1.scatter(power, rpm, c = c1, marker = "v")
par2.scatter(power, efficiency, c=c2, marker = "p")
par3.scatter(power, temp, c=c3, marker = "D")

mean_voltage = np.mean(voltage)
max_speed = (np.max(rpm)/60)*(prop_pitch/39.37)
t = "Voltage = " + str(round(mean_voltage, 2)) + "V    " + "Max speed = "+ str(round(max_speed,2)) + "m/s"


plt.text(65, -35, t, ha='center',fontsize= 18, wrap=True)
title = motor + " " + prop + " " + str(prop_size) + " " + str(prop_pitch) + " " + esc 
plt.title(title,loc='left')
#plt.subplots_adjust(left = 0.21, right = 0.75 , bottom = 0.11, top = 0.88, wspace = 0.2, hspace = 0.2)
fig.savefig(str(title + ".png"))
plt.show()
