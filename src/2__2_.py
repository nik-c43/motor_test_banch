import serial
import matplotlib.pyplot as plt
import numpy as np

from mpl_toolkits import axisartist
from mpl_toolkits.axes_grid1 import host_subplot
from mpl_toolkits.axes_grid1.axes_divider import Divider
import mpl_toolkits.axes_grid1.axes_size as Size
import csv

def res_to_image(throttle, voltage, power, thrust, temp, rpm, efficiency, prop, prop_size, prop_pitch, motor, esc):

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
    plt.title(title)
    #plt.subplots_adjust(left = 0.21, right = 0.75 , bottom = 0.11, top = 0.88, wspace = 0.2, hspace = 0.2)
    fig.savefig(str(title + ".png"))
    plt.show()

def test():
    #read first line and clear buffer
    line = ser.readline().decode().strip()
    throttle = list()
    current = list()
    voltage = list()
    thrust = list() 
    temp = list()
    rpm = list()
    power = list()
    efficiency = list()
    #better to specify exact models
    #blur - 1.9; gemfan3 - 1.2; gemfan5-1.62
    """
    prop_size = "2.5" #5 лезвий фиол
    prop = "Gemfan 63mm-5"
    prop_pitch = 1.65
    """
    '''
    prop_size = "2.5" #синий 3 лопасти
    prop = "Gemfan 2512-3"
    prop_pitch = 1.2
    '''
    '''
    prop_size = "2" #красный маленький
    prop = "EMAX AVAN BLUR"
    prop_pitch = 1.9
    '''
    '''
    prop_size = "2.5" #красный большой
    prop = "EMAX AVAN BLUR"
    prop_pitch = 1.9
    '''
    
    prop_size = "2.5" #2 лопасти
    prop = "Gemfan 65mm-2"
    prop_pitch = 1.3
    
    '''
    prop_size = "2" #белый мелкий
    prop = "AVAN MICRO 2x2.2x4"
    prop_pitch = 2.2
    '''
    esc = "JHEMCU EM40A 4in1 ESC"
    motor = "Rcinpower GTS V2 1202.5 11500KV"
    fields = ['motor','esc name','prop size','prop name', 'throttle', 'current', 'voltage', 'thrust', 'temperature', 'rpm', 'power', 'efficiency']
    data_to_csv = list()
    filename = "records.csv"
    line = ser.readline().decode().strip()
    while line != 'e':
            
        if line:
            print("Received:", line)
        data = line.split('\t') #resive line <speed>\t<current>\t<voltage>\t<thrust>\t<temperature>\t<rpm>
        throttle.append(float(data[0]))
        current.append(float(data[1]))
        voltage.append(float(data[2]))
        thrust.append(float(data[3]))
        temp.append(float(data[4]))
        rpm.append(float(data[5]))
        data.insert(0, prop)
        data.insert(0, prop_size)
        data.insert(0, prop_pitch)
        data.insert(0, esc)
        data.insert(0, motor)
        power.append(round(current[-1]*(voltage[-1]), 3))
        efficiency.append(round(thrust[-1]/power[-1],3))
        data.append(power[-1])
        data.append(efficiency[-1])
        #write format <motor name>,<ESC name>,<prop size>,<prop name>,<throttle>, <current>, <voltage>, <thrust>, <temperature>, <rpm>
        data_to_csv.append(data)
        line = ser.readline().decode().strip()
    print("Received:", ser.readline().decode().strip())
    # writing to csv file
    with open(filename, 'a', newline='') as csvfile:
        # creating a csv writer object
        csvwriter = csv.writer(csvfile)

        # writing the fields ones
        #csvwriter.writerow(fields)

        # writing the data rows
        csvwriter.writerows(data_to_csv)
    '''
    power = [float(c)*float(v) for c,v in zip(current, voltage)]
    efficiency = [float(g) / float(w) for g,w in zip(thrust, power)]
    '''
    res_to_image(throttle=throttle, voltage=voltage, power=power, thrust=thrust, temp=temp, rpm=rpm, efficiency=efficiency, prop=prop, prop_size=prop_size, prop_pitch=prop_pitch, motor=motor, esc=esc )
#--Main cod--
    
# Configure the COM port
port = "COM9"  # Replace with the appropriate COM port name
baudrate = 9600

try:
    # Open the COM port
    ser = serial.Serial(port, baudrate=baudrate)
    print("Serial connection established.")

    # Read data from the Arduino
    while True:
        line = ser.readline().decode().strip()
        while line != 'e':  #'e' means end of arduino's massage
            # Read a line of data from the serial port
            if line:
                print("Received:", line)
            line = ser.readline().decode().strip()
        command = input("Enter a command: ")
        ser.write(command.encode())
        if command == 't':  #get test's data and show it
            test()
            break
        if command == 'e':
            break
        
except serial.SerialException as se:
    print("Serial port error:", str(se))

except KeyboardInterrupt:
    pass

finally:
    # Close the serial connection
    if ser.is_open:
        ser.close()
        print("Serial connection closed.")


