
#include <Servo.h>  //for esc 
#include <HX711_ADC.h>  //for thrust measurement
#include <max6675.h>

#define volt_pin A1 
#define current_pin A0

#define potPin A2 //pot for manual control

#define HX711_dout 9 //mcu > HX711 dout pin
#define HX711_sck 8 //mcu > HX711 sck pin

#define ESCpin 6  //esc data cabel


#define thermoDO  12
#define thermoCS  11
#define thermoCLK  10


int temp = 0;
int max_current = -11.5;
MAX6675 thermocouple(thermoCLK, thermoCS, thermoDO);

Servo ESC;     // create servo object to control the ESC
//HX711 constructor:
HX711_ADC LoadCell(HX711_dout, HX711_sck);

int potValue;  // value from the analog pin
int count = 0;  //counter for geting mean values
long int current;  //current value
float thrust;
int thrust_count = 0; //XH711 works slower then current sensor

int time;
int timer_step = 1500; //time for loadsell to take one value

int speed = 0;
int max_speed = 100; 
int speed_step = 5;

unsigned long rpm = 0;
unsigned long millisBefore;
volatile long objects;
int stat_objects_per_100_mils = 1;
long past_rpm[3] = {0,0,0};

int pol_num = 6;   //replace with a value corresponding to the motor

void loadsell_setup(){
  Serial.println("Starting scale setup...");
  float calibrationValue; // calibration value
  calibrationValue = 1035.0; //use this or run new calibraton (diferent sketch)
  LoadCell.begin();
  //LoadCell.setReverseOutput();
  unsigned long stabilizingtime = 2000; // tare preciscion can be improved by adding a few seconds of stabilizing time
  boolean _tare = true; //set this to false if you don't want tare to be performed in the next step
  LoadCell.start(stabilizingtime, _tare);
  if (LoadCell.getTareTimeoutFlag()) {
    Serial.println("Timeout, check MCU>HX711 wiring and pin designations");
  }
  else {
    LoadCell.setCalFactor(calibrationValue); // set calibration factor (float)
    Serial.println("Startup is complete");
  }
  while (!LoadCell.update());
  Serial.print("Calibration value: ");
  Serial.println(LoadCell.getCalFactor());
  Serial.print("HX711 measured conversion time ms: ");
  Serial.println(LoadCell.getConversionTime());
  Serial.print("HX711 measured sampling rate HZ: ");
  Serial.println(LoadCell.getSPS());
  Serial.print("HX711 measured settlingtime ms: ");
  Serial.println(LoadCell.getSettlingTime());
  Serial.println("Note that the settling time may increase significantly if you use delay() in your sketch!");
  if (LoadCell.getSPS() < 7) {
    Serial.println("!!Sampling rate is lower than specification, check MCU>HX711 wiring and pin designations");
  }
  else if (LoadCell.getSPS() > 100) {
    Serial.println("!!Sampling rate is higher than specification, check MCU>HX711 wiring and pin designations");
  }
}

float get_V(){
  return(analogRead(volt_pin)*0.0244); 
}
float get_temp(){
  // For the MAX6675 to update, you must delay AT LEAST 250ms between reads!
  return(thermocouple.readCelsius()*1 - 7);  //check 
}
void count_rpm() {
    objects++;
}
void list_commands(){
  Serial.println("Send 't' to start test");
  Serial.println("Send 'c' to tare and calibrate loadsell");
  Serial.println("Send 'm' to switch to manual control");
}
void test(){
  float current_float = 0;
  static boolean newDataReady = 0;
  bool test_done = false;
  speed = 0;
  while(test_done != true){
    //uncoment change speed step
    
    speed = speed + speed_step;
    speed = constrain(speed, 0 ,100);
    int control = map(speed, 0, 100, 0, 180);
    ESC.write(control);
    delay(10);  // let motor to get to speed
    LoadCell.refreshDataSet();
    int countA = 0;  // count current sempls number
    int countG = 0;  // count thrust sempls number
    time = millis();
    thrust = 0;
    objects = 0;

    while(int(millis()) - time < timer_step){
      current = current + (analogRead(current_pin) - 512);
      countA++;
        // check for new data/start next conversion:
      if (LoadCell.dataWaitingAsync()) newDataReady = true;

      if (newDataReady) {
        thrust = thrust + LoadCell.getData(); //get data from XH711
        newDataReady = 0;
        countG++;
      }
      if (millis() - millisBefore > 100) {
        rpm = ((objects-stat_objects_per_100_mils)*600)/pol_num;
        if(rpm <= 110){
          rpm = 0;
        }
        past_rpm[2] = past_rpm[1];
        past_rpm[1] = past_rpm[0];
        past_rpm[0] = rpm;
        rpm = ((past_rpm[2]+past_rpm[1]+past_rpm[0])/3);
        if (rpm > 200000){
          rpm = 0;
        }

        objects = 0;
        millisBefore = millis();
      }
    }
    //noInterrupts();
    
    thrust = (thrust / countG);
    temp = get_temp();
    //current_float = (current / countA)*0.0468; //original 'magic' number 0.039
    //msg format <speed>\t<current>\t<voltage>\t<thrust>\t<temperature>\t<rpm>\n
    Serial.print(speed);
    Serial.print("\t");
    Serial.print((current / countA)*0.0468); 
    Serial.print("\t");
    Serial.print(get_V());
    Serial.print("\t");
    Serial.print(thrust);
    Serial.print("\t");
    Serial.print(1);
    Serial.print("\t");
    Serial.println(rpm);
    
    //end by temp
    if(temp >= 40){
      Serial.println('e');
      Serial.println("!!!Hight temperature warning!!!");
      test_done = true;
    }
    //end by current
    if((current / countA)*0.0468 > max_current){
      Serial.println('e');
      Serial.println("!!!Hight current warning!!!");
      test_done = true;
    }
    //end by thrust
    if(thrust > 950){
      test_done = true;
      break;
    }
    current = 0;
    //end by speed
    if(speed >= max_speed*0.98){
     test_done = true;
     control = 0;
     Serial.println("e");
     Serial.println("Test done correctly");
    }
  }
  //ESC.write(0);  //hard stop
  
  list_commands();
  //soft stop
  while(speed > 0){
    speed = speed - 1;
    ESC.write(speed);
    delay(50);
  }

}
void manual(){ // 
  objects = 0; //set rpm count to zero
  millisBefore = millis(); //save start time
  current = 0; 
  long int t0 = millis();
  while(true){
    //repeat until enterupt from keyboard
    if (Serial.available() > 0) {
      char inByte = Serial.read();
      Serial.println(inByte);
        if (inByte == 'e'){
            break;
        }
    }
    
    static boolean newDataReady = 0;

    // check for new data/start next conversion:
    if (LoadCell.update()) newDataReady = true;
    if (newDataReady) {
      newDataReady = 0;
    }
    if(millis() - t0 > 1500){
      noInterrupts();
      thrust =LoadCell.getData(); //get data from XH711
      potValue = analogRead(potPin);   // reads the value of the potentiometer (value between 0 and 1023)
      potValue = map(potValue, 0, 1024, 0, 100);
      //msg format <speed>\t<current>\t<voltage>\t<thrust>\t<temperature>\t<rpm>\n
      Serial.print("Throttle: ");
      Serial.print(potValue);

      Serial.print("  Current: ");       
      Serial.print((current / count)*39); //get mean of 100 measurements and multiplay by sensor scale
      Serial.print(" mAmp");

      Serial.print("  Voltage ");
      Serial.print(get_V());
      Serial.print(" Volts");

      Serial.print("  Thrust: ");
      Serial.print(thrust);    
      Serial.print(" g");
      
      Serial.print("  Temp: ");
      Serial.print(get_temp());
      Serial.print(" *C");

      Serial.print("   efficiency(g/w): ");
      Serial.print((thrust)/((((current / current)*39))*get_V()*0.001));
      Serial.print("  RPM: ");
      Serial.println(rpm);

      
      t0 = millis();
      current = 0;
      count = 0;
      interrupts();
    }
    potValue = analogRead(potPin);   // reads the value of the potentiometer (value between 0 and 1023)
    //Serial.print("potValue: ");
    //Serial.println(potValue);
    potValue = map(potValue, 0, 1023, 0, 180);   // scale it to use it with the servo library (value between 0 and 180)
    ESC.write(potValue);    // Send the signal to the ESC


    count++;
    current = current + (analogRead(current_pin) - 512);  //save current value to get mean
    
    // get new rpm value every 0.1 second
    if (millis() - millisBefore > 100) {
      //update rpm array
      rpm = ((objects-stat_objects_per_100_mils)*600)/pol_num;
      if(rpm <= 110){
      rpm = 0;
      }
      past_rpm[2] = past_rpm[1];
      past_rpm[1] = past_rpm[0];
      past_rpm[0] = rpm;
      //get mean rpm
      rpm = ((past_rpm[2]+past_rpm[1]+past_rpm[0])/3);
      if (rpm > 200000){
          rpm = 0;
      }
      objects = 0;
      millisBefore = millis();
  }
    
      
    //end by temp
    if(temp >= 70){
      Serial.println("!!!Hight temperature warning!!!");
      while(speed > 0){
        speed = speed - 1;
        ESC.write(speed);
        delay(50);
      }
      speed = 0;
      ESC.write(0);
      break;
    }
  }

  //soft stop
  while(speed > 0){
    speed = speed - 1;
    ESC.write(speed);
    delay(50);
  }
  list_commands();
}
void setup() {
  // Attach the ESC
  ESC.attach(ESCpin,1000,2000); // (pin, min pulse width, max pulse width in microseconds) 
  Serial.begin(9600);

  loadsell_setup();

  attachInterrupt(1, count_rpm, FALLING);

  pinMode(potPin, INPUT);

  Serial.println();
  //Serial.println("OK");
  list_commands();
  Serial.println('e');
}

void loop() {
  //test_1();
  ESC.write(0);
  if (Serial.available() > 0) {
    char inByte = Serial.read();
    Serial.println(inByte);
    if (inByte == 'c'){
        loadsell_setup();
    }
    if (inByte == 't'){
      //Serial.println("start");
      //test
      time = millis(); //set test start time
      test();
      
    }
    if (inByte == 'm'){
      //Serial.println("start");
      //test
        time = millis(); //set test start time
        manual();
        
  }
  }
}
