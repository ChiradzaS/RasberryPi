from tkinter import *
import time
import re
import sqlite3





    

DATABASE = 'database.db'


class mySerialport1():
    
    def get_db():
        db = sqlite3.connect(DATABASE)
        return db
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT usbPort FROM settings  WHERE id = 1')
    urlturple = cursor.fetchone()

    usbport = str(urlturple[0])
    
    
    
    import serial, time    #initialization and open the port
    global ser
    ser = serial.Serial()        
    ser.port = usbport
    #ser.port = "COM13"
    ser.baudrate = 9600
    ser.bytesize = serial.EIGHTBITS #number of bits per bytes
    ser.parity = serial.PARITY_NONE #set parity check: no parity
    ser.stopbits = serial.STOPBITS_ONE #number of stop bits
    #ser.timeout = None          #block read
    ser.timeout = 10            #non-block read
    #ser.timeout = 2              #timeout block read
    ser.xonxoff = False     #disable software flow control
    ser.rtscts = False     #disable hardware (RTS/CTS) flow control
    ser.dsrdtr = False       #disable hardware (DSR/DTR) flow control
    #ser.writeTimeout = 2     


    




    def myOpenSerialPort():
        try:
            if not ser.isOpen():  # Check if the serial port is not already open
                ser.open()  # Open the serial port if it's not already open
        except Exception as error:
            
            try:
                ser.close()
               
            except Exception as inner_error:
                time.sleep(3) 
           
             # Add a delay before retrying (1 second in this case)

    # Call the function
    myOpenSerialPort1()


                 

    def myReadbyte():
        if ser.isOpen():
            try:
                response = ser.read(8).decode('utf-8')
                pattern = r'\d{4}+\.\d+'
                match = re.search(pattern,response)
                
                
                if match is not None:
                    return match.group(0)
                        
                    
                #else:
                    #return None 
#                 #return response
#                 numbers = response.split('wn-')[1]
#                 reversed_numbers = numbers[::-1]
#                 return numbers
#                 match = re.match(r'(\d{4})=(\d{1})', reversed_numbers)
#                 if match:
#                     value1 = match.group(1)
#                     value2 = match.group(2)
                    
                    # Check if values are not null
#                     if value1 is not None and value2 is not None:
#                         return value1[::-1] + value2[::-1]  # Return the extracted values
                
                                                                                              
                    
              # Assuming response is in bytes, decode it to string
                
                # Use regular expression to check if response matches expected format
                #match = re.match(r'(\d{4})=(\d{2})', response)
                #if match:
                    #value1 = match.group(1)
                    #value2 = match.group(2)
                    
                    # Check if values are not null
                    #if value1 is not None and value2 is not None:
                        #return value1[::-1] + value2[::-1]  # Return the extracted values

            except Exception as error:
                print("Error communicating: " + str(error))
        else:
            print("Cannot open serial port")


            


            

    def closeAndOpenSerialPort():
        try:
            if ser.isOpen():  # Check if the serial port is open
                ser.close()  # Close the serial port
                
            ser.open()  # Open the serial port
            
        except Exception as error:
            print("Error:", error)


    def closeAndExitSerialPort():
        try:
            if ser.isOpen():  # Check if the serial port is open
                ser.close()  # Close the serial port
            else:
                print("Serial port is not open.")
            
        except Exception as error:
            print("Error:", error)



    



    def showData():
            
            mySerialport1() #Create serial port.
            mySerialport1.myOpenSerialPort() #Open the port.

            #Get serial data forever and write to GUI
            while(True):

                #getting serial data
                foo= mySerialport1.myReadbyte()
                
                #writing serial data to display.
                #Application.writeDisplay(foo)   #Place holder for writing to GUI text window.
                

                #For development, print to shell instead.
                try:
                    print(foo.decode()) 
                except:
                    print(foo) 



if __name__ == "__main__":
    #root = Tk()
    #root.title('Text widget test')
    #app = Application(root)
    #app.mainloop()       

    #Open the serial port and get date.    
    mySerialport1()  # Create serial port.
    mySerialport1.myOpenSerialPort()  # Open the port.

    while True:
        try:
            foo = mySerialport1.myReadbyte()
            if foo is not None:
             print(foo)
            # If foo is None, continue to the next iteration of the loop
            #continue
        except Exception as e:
            # Handle any exceptions that might occur during reading
            print("Error:", e)
        






