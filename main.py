from machine import TouchPad, Pin,PWM
from MX1508 import *
from micropython import const
import uasyncio as asio
from BLEUART import *
import mfrc522
import reader

rfid_enabled = False
debug=0
motor_right = MX1508(26, 25)
motor_left = MX1508(33, 32)
motor_right.set_accel(25) 
motor_left.set_accel(25)


def stop():
    motor_right.set_target(0)
    motor_left.set_target(0)
sp=800
rfid_enabled = False
an_sides=0
an_up = 0
on=0
comand=''
pwm_up = PWM(Pin(16,Pin.OUT))
pwm_sides = PWM(Pin(17,Pin.OUT))
pwm_up.freq(50)
pwm_up.duty(0)
pwm_sides.freq(50)
pwm_sides.duty(0)

def map(x, in_min, in_max, out_min, out_max):
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)
def servo(pin, angle):
    pin.duty(map(angle, 0, 180, 20, 120)) 


        

def on_rx():
    global comand,on
    on=1
    comand=uart.read().decode()
    #print(comand)
    comand=comand[2:]

ble = bluetooth.BLE()
uart = BLEUART(ble)
uart.irq(handler=on_rx)     
                


#async def rdr(int_ms):
 #   while True:
        # Передаем текущее состояние флага в задачу ридера
  #      await reader.reader_task(rfid_enabled) 
   #     await asio.sleep_ms(int_ms)

async def do_it(int_ms):
    global an_up, on, comand, rfid_enabled, an_sides
    rfid_enabled = False
    last_comand = ''
    while 1:
        await asio.sleep_ms(int_ms)
        #drive motors
        if comand=='11:':
            motor_left.set_target(sp)
        if comand=='219':
            motor_right.set_target(sp)
        if comand=='318':
            motor_left.set_target(-sp)
        if comand=='417':
            motor_right.set_target(-sp)

        if (comand=='10;')or(comand=='20:') or(comand=='309') or (comand=='408'):
            stop()
        
        motor_right.tick()
        motor_left.tick()
            
        # drive servo
        if comand=='813' and on:
            an_sides +=30
            on=0
            if an_sides>180:
                an_sides=180
        if comand=='714' and on:
            an_sides-=30
            on=0
            if an_sides<0:
                an_sides=0
        if comand=='516' and on:
            an_up+=30
            on=0
            if an_up>180:
                an_up=0
        if comand=='615' and on:
            an_up-=30
            on=0
            if an_up<0:
                an_up=0
        servo(pwm_up, an_up)
        servo(pwm_sides, an_sides)
                
#         if comand == '615':
#             rfid_enabled = True
#             comand = ''
#         if comand == '606':
#             rfid_enabled = False
#             comand = ''
# #             
#         # Вне условий проверки команд (в конце цикла do_it):
#         if rfid_enabled:
#             # Создаем задачу, чтобы она работала параллельно и не тормозила цикл
#             asio.create_task(reader.reader_task(True))



        
        

# define loop
loop = asio.get_event_loop()

#create looped tasks
loop.create_task(do_it(5))


# loop run forever
loop.run_forever()

#uart.close()