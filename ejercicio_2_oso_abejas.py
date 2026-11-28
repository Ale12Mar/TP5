"""
UNJu - Facultad de Ingeniería
Teoría de Sistemas Operativos (TSO) - Ciclo Lectivo 2026
Cátedra: Ing. María Fernanda Vázquez - JTP: Ing. Fabio D. Argañaraz

"""
"""
Ejercicio Práctico N° 2: El Problema del Oso y las Abejas
Bibliografía de Referencia:
- Silberschatz: Cap. 6.6 (Problemas clásicos de sincronización)
- Stallings: Cap. 5.4 (Sincronización con semáforos)
"""

import sys
import threading
import time
import random

# Configuración UTF-8 para consola Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

M = 10                  # Capacidad del tarro de miel
NUM_ABEJAS = 5          # Número de abejas obreras
tarro_miel = 0          # Variable compartida
simulacion_activa = True

# 1. Mecanismos de sincronización requeridos por el enunciado y el test
mutex = threading.Lock()
sem_oso = threading.Semaphore(0)
sem_tarro_disponible = threading.Semaphore(1)

lock_print = threading.Lock()

def log(msg):
    with lock_print:
        print(msg)

def abeja(id_abeja):
    global tarro_miel, simulacion_activa
    while simulacion_activa:
        time.sleep(random.uniform(0.05, 0.2))
        
        # 1. Esperar a que el tarro esté disponible (no lleno ni siendo comido)
        sem_tarro_disponible.acquire()
        
        # 2. Entrar en exclusión mutua con el tarro
        with mutex:
            # Si la simulación terminó mientras esperaba el semáforo, liberar y salir
            if not simulacion_activa:
                sem_tarro_disponible.release()
                break

            # 3. Depositar una porción de miel
            tarro_miel += 1
            log(f"🐝 Abeja {id_abeja} depositó miel. Nivel del tarro: {tarro_miel}/{M}")

            # 4. Si el tarro alcanzó su capacidad M, despertar al oso (sin liberar sem_tarro_disponible)
            if tarro_miel == M:
                log(f"🍯 ¡Tarro lleno! Abeja {id_abeja} despierta al oso.")
                sem_oso.release()
            else:
                # 5. Si aún queda espacio, permitir que otra abeja acceda al tarro
                sem_tarro_disponible.release()

def oso(max_tarros=2):
    global tarro_miel, simulacion_activa
    tarros_comidos = 0
    while tarros_comidos < max_tarros and simulacion_activa:
        # 1. Esperar pasivamente hasta que una abeja señale que el tarro está lleno
        log("💤 Oso durmiendo esperando que se llene el tarro...")
        sem_oso.acquire()

        if not simulacion_activa:
            break

        # 2. Comerse toda la miel en exclusión mutua
        with mutex:
            log(f"🐻 ¡Oso despierto! Comiendo las {tarro_miel} porciones de miel...")
            time.sleep(random.uniform(0.1, 0.25))
            tarro_miel = 0
            # 3. Incrementar contador de tarros comidos
            tarros_comidos += 1
            log(f"😋 Oso terminó el tarro #{tarros_comidos}/{max_tarros}.")

        # 4. Avisar a las abejas que el tarro está vacío y disponible nuevamente
        sem_tarro_disponible.release()
        
    simulacion_activa = False
    # Liberar el semáforo por si alguna abeja quedó esperando al finalizar la simulación
    sem_tarro_disponible.release()

if __name__ == "__main__":
    print("=" * 60)
    print(" Iniciando Simulación: El Oso y las Abejas (UNJu FI)")
    print("=" * 60)

    hilo_oso = threading.Thread(target=oso, args=(2,), name="Oso")
    hilos_abejas = [
        threading.Thread(target=abeja, args=(i,), name=f"Abeja-{i}")
        for i in range(1, NUM_ABEJAS + 1)
    ]

    hilo_oso.start()
    for t in hilos_abejas:
        t.start()

    hilo_oso.join()
    for t in hilos_abejas:
        t.join()

    print("=" * 60)
    print(" Simulación del Oso y las Abejas finalizada.")
    print("=" * 60)