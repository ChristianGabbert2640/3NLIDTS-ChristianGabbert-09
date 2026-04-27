import tkinter as tk
from tkinter import messagebox
import serial
import time
import threading

# Configuracipn inicial
arduino_port = "COM4" # Cambia esto al puerto donde este tu Arduino
baud_rate = 9600
arduino = None # Variable para la conexion serial

def conectar():
    global arduino
    try:
        arduino = serial.Serial(arduino_port, baud_rate)
        time.sleep(2) # Espera para que se establezca la conexion
        lbConection.config(text="Estado: Conectado", fg="green")
        messagebox.showinfo("Conexion", "Conexion establecida.")
        iniciar_lectura() # Inicia la lectura de datos en un hilo separado
    except serial.SerialException:
        messagebox.showerror("Error", "No se pudo conectar al Arduino. Verifique el puerto.")

def desconectar():
    global arduino
    if arduino and arduino.is_open:
        arduino.close()
        lbConection.config(text="Estado: Desconectado", fg="red")
        messagebox.showinfo("Conexion", "Conexion terminada.")
    else:
        messagebox.showwarning("Advertencia", "No hay conexion activa.")

def enviar_limite():
    global arduino
    if arduino and arduino.is_open:
        try:
            limite = tbLimTemp.get()
            if limite.isdigit(): # Verifica si el limite es un numero valido
                arduino.write(f"{limite}\n".encode()) # Envia el limite al Arduino
                messagebox.showinfo("Enviado", f"Límite de temperatura({limite}°C) enviado.")
            else:
                messagebox.showerror("Error", "Ingrese un valor numerico para el limite.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo enviar el limite: {e}")
    else:
        messagebox.showwarning("Advertencia", "Conectese al Arduino antes de enviar el limite.")

def leer_arduino():
    global arduino
    while arduino and arduino.is_open:
        try:
            data = arduino.readline().decode().strip() # Lee los datos de temperatura
            if "Temperatura" in data: # Filtra solo las lineas que contienen temperatura
                temp_value = data.split(":")[1].strip().split(" ")[0]
                lbTemp.config(text=f"{temp_value} °C")
            time.sleep(1)
        except Exception as e:
            print(f"Error leyendo datos: {e}")
            break

def iniciar_lectura():
    # Funcion para iniciar la lectura en un hilo separado para no bloquear la GUI
    thread = threading.Thread(target=leer_arduino)
    thread.daemon = True
    thread.start()

# Interfaz Grafica (GUI)
root = tk.Tk()
root.title("Interfaz de Monitoreo de Temperatura")
root.geometry("300x350")

# Etiquetas de temperatura
lbTitleTemp = tk.Label(root, text="Temperatura Actual", font=("Arial",12))
lbTitleTemp.pack(pady=10)
lbTemp = tk.Label(root, text="-- °C", font=("Arial", 24))
lbTemp.pack()

# Etiqueta de estado de conexion
lbConection = tk.Label(root, text="Estado: Desconectado", fg="red",font=("Arial", 10))
lbConection.pack(pady=5)

# Entrada para el limite de temperatura
lbLimitTemp = tk.Label(root, text="Límite de Temperatura:")
lbLimitTemp.pack(pady=5)
tbLimTemp = tk.Entry(root, width=10)
tbLimTemp.pack(pady=5)

# Botones
btnEnviar = tk.Button(root, text="Enviar Limite",command=enviar_limite, font=("Arial", 10))
btnEnviar.pack(pady=5)
btnConectar = tk.Button(root, text="Conectar", command=conectar, font=("Arial", 10))
btnConectar.pack(pady=5)
btnDesconectar = tk.Button(root, text="Desconectar",command=desconectar, font=("Arial", 10))
btnDesconectar.pack(pady=5)
root.mainloop()