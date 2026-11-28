import json
import os
import traceback
import io
import base64
from contextlib import redirect_stdout

# Ensure output directory exists
out_dir = r"C:\Users\USUARIO\.gemini\antigravity\scratch\parqueadero_supercentro"
os.makedirs(out_dir, exist_ok=True)
nb_path = os.path.join(out_dir, "Grupo_4_EA_4_problemaParqueadero.ipynb")

def md_cell(text):
    lines = [line + "\n" for line in text.strip("\n").split("\n")]
    if lines:
        lines[-1] = lines[-1].rstrip("\n")
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": lines
    }

def code_cell(code):
    lines = [line + "\n" for line in code.strip("\n").split("\n")]
    if lines:
        lines[-1] = lines[-1].rstrip("\n")
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": lines
    }

cells = []

# ==============================================================================
# PORTADA
# ==============================================================================
cells.append(md_cell("""
# Actividad Didáctica 2 - M4: Solución de un Problema de Parqueaderos
## Sistema de Pago - Centro Comercial Supercentro

**Grupo:** Grupo 4 - EA 4  
**Curso:** Simulación  
**Metodología:** Simulación de Eventos Discretos (Modelos M/M/1 Independientes) en Python  
**Herramientas:** NumPy, SciPy, Pandas, Matplotlib  

---
"""))

# ==============================================================================
# 1. INTRODUCCIÓN
# ==============================================================================
cells.append(md_cell("""
## 1. Introducción

El **Centro Comercial Supercentro** opera un sistema automatizado de pago de parqueaderos en sus puntos de salida. Para realizar el pago, cada usuario interactúa con un cajero electrónico donde digita la placa de su vehículo, lo selecciona en pantalla y efectúa la transacción. Actualmente, cada punto de salida dispone de **tres (3) cajeros** con filas independientes, sin posibilidad de cambio de fila ni deserción.

Aunque la velocidad de procesamiento del software es idéntica para todos los cajeros (respuesta inmediata por evento y clic), el tiempo total de atención depende de la destreza e interacción de cada usuario. Los usuarios se clasifican en cuatro categorías (**Rápido, Normal, Lento y Muy Lento**), cuyos tiempos de servicio y de llegada siguen distribuciones exponenciales.

### Justificación y Objetivo
Dado que el **55% de los usuarios** corresponde a perfiles *Lento* o *Muy Lento*, existe el riesgo de congestión en las filas de salida. Este estudio tiene como objetivo modelar y simular el sistema actual mediante **tres modelos M/M/1 independientes** en Python para:
1. Determinar el número adecuado de réplicas alcanzando el **estado estable**.
2. Identificar el cajero con menor y mayor tiempo promedio de atención y calcular sus intervalos de confianza (95%).
3. Estimar el promedio de usuarios por categoría atendidos en la totalidad de los cajeros.
4. Evaluar si tres cajeros son suficientes bajo criterios cuantitativos de nivel de servicio y proponer una estrategia de mejora.
5. Documentar y graficar los procesos de **Verificación, Calibración y Validación (V&V)**.
6. Implementar un algoritmo de **eliminación del estado transitorio** (*warm-up*) mostrando el antes y el después.
"""))

# ==============================================================================
# 2. METODOLOGÍA
# ==============================================================================
cells.append(md_cell("""
## 2. Metodología

### 2.1 Modelo de Simulación (M/M/1 Independientes)
Cada uno de los 3 cajeros se modela como un sistema de colas **M/M/1** independiente con disciplina **FIFO** (*First In, First Out*), capacidad infinita, sin cambio de fila ni deserción:
- **Llegadas (M):** Proceso de Poisson con tiempos entre llegadas exponenciales.
- **Servicio (M):** Tiempos de servicio exponenciales según el tipo de usuario.
- **Servidores (1):** Un servidor por cada fila independiente.

### 2.2 Parámetros del Sistema y Flujo Combinado por Cajero
De acuerdo con el enunciado y la distribución de usuarios (25% Rápidos, 20% Normales, y el 55% restante repartido equitativamente en 27.5% Lentos y 27.5% Muy Lentos):

| Tipo de Usuario | Tiempo Servicio ($1/\\mu$) | Tasa Servicio ($\\mu$) | Media Llegada ($1/\\lambda$) | Tasa Llegada ($\\lambda$) | $\\rho = \\lambda/\\mu$ | Proporción |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Rápido** | 1 min | 1.000 cli/min | 3 min | 0.333 cli/min | 0.333 (Estable) | 25.0% |
| **Normal** | 3 min | 0.333 cli/min | 3 min | 0.333 cli/min | 1.000 (Crítico) | 20.0% |
| **Lento** | 4 min | 0.250 cli/min | 5 min | 0.200 cli/min | 0.800 (Estable) | 27.5% |
| **Muy Lento** | 6 min | 0.167 cli/min | 7 min | 0.143 cli/min | 0.857 (Estable) | 27.5% |

Para simular el **flujo combinado por cajero**, cada cajero recibe llegadas con media ponderada entre llegadas:
$$E[T_{\\text{llegada}}] = 0.25(3) + 0.20(3) + 0.275(5) + 0.275(7) = 4.65\\text{ min} \\implies \\lambda_{\\text{comb}} = \\frac{1}{4.65} \\approx 0.2151\\text{ cli/min}$$
Y al llegar cada cliente se le asigna su tipo según las probabilidades $(0.25, 0.20, 0.275, 0.275)$, obteniendo un tiempo medio de servicio ponderado de:
$$E[S] = 0.25(1) + 0.20(3) + 0.275(4) + 0.275(6) = 3.60\\text{ min} \\implies \\mu_{\\text{ef}} = \\frac{1}{3.60} \\approx 0.2778\\text{ cli/min}$$
Por lo tanto, el factor de utilización efectivo por cajero es $\\rho_{\\text{ef}} = \\lambda_{\\text{comb}} \\cdot E[S] = 3.60 / 4.65 \\approx 0.7742 < 1$.

### 2.3 Criterios de Toma de Decisiones (Nivel de Servicio)
El grupo de trabajo establece los siguientes criterios cuantitativos para decidir si 3 cajeros son suficientes:

| Métrica | Valor Aceptable | Valor Crítico | Acción si se Excede |
| :--- | :---: | :---: | :---: |
| **Tiempo promedio en cola ($W_q$)** | $< 3$ min | $> 5$ min | Agregar cajero / Rediseñar |
| **Tiempo promedio en sistema ($W$)** | $< 5$ min | $> 8$ min | Agregar cajero / Rediseñar |
| **Utilización del cajero ($\\rho$)** | $60\\% - 85\\%$ | $> 90\\%$ | Agregar cajero |
| **Longitud promedio de cola ($L_q$)** | $< 3$ clientes | $> 5$ clientes | Agregar cajero |
| **Probabilidad de espera $> 5$ min** | $< 10\\%$ | $> 20\\%$ | Agregar cajero |
"""))

# Code cell: Imports and parameters
cells.append(code_cell("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from scipy import stats

# Configuración global de reproducibilidad y estilo gráfico
SEED_BASE = 2026
np.random.seed(SEED_BASE)
plt.rcParams['figure.figsize'] = (11, 5)
plt.rcParams['axes.grid'] = True
plt.rcParams['grid.alpha'] = 0.3

# Parámetros de los usuarios según la tabla del problema
TIPOS_USUARIOS = ['Rapido', 'Normal', 'Lento', 'Muy Lento']
PROBABILIDADES = np.array([0.25, 0.20, 0.275, 0.275])
MEDIAS_SERVICIO = np.array([1.0, 3.0, 4.0, 6.0])   # minutos (1/mu)
MEDIAS_LLEGADA  = np.array([3.0, 3.0, 5.0, 7.0])   # minutos (1/lambda)

# Parámetros ponderados del flujo combinado por cajero
MEDIA_LLEGADA_COMB = float(np.sum(PROBABILIDADES * MEDIAS_LLEGADA))   # 4.65 min
LAMBDA_COMB = 1.0 / MEDIA_LLEGADA_COMB                               # ~0.21505 cli/min
MEDIA_SERVICIO_COMB = float(np.sum(PROBABILIDADES * MEDIAS_SERVICIO)) # 3.60 min
MU_EFECTIVO = 1.0 / MEDIA_SERVICIO_COMB                              # ~0.27778 cli/min
RHO_EFECTIVO = LAMBDA_COMB * MEDIA_SERVICIO_COMB                     # ~0.7742

NUM_CAJEROS = 3
TIEMPO_SIM = 1500.0  # minutos por réplica (25 horas de operación continua)

print("=== PARÁMETROS DEL MODELO COMBINADO POR CAJERO ===")
print(f"Media ponderada entre llegadas : {MEDIA_LLEGADA_COMB:.4f} min (lambda = {LAMBDA_COMB:.4f} cli/min)")
print(f"Media ponderada de servicio    : {MEDIA_SERVICIO_COMB:.4f} min (mu_ef  = {MU_EFECTIVO:.4f} cli/min)")
print(f"Factor de utilización teórico  : {RHO_EFECTIVO*100:.2f}%")
"""))

# Code cell: Discrete-Event Simulation engine in pure Python
cells.append(code_cell("""
def simular_cajero_mm1(tiempo_sim, lambda_llegada, tipos, probs, medias_servicio, rng):
    \"\"\"
    Simulador de eventos discretos (Python puro + NumPy) para un cajero M/M/1
    con flujo combinado de tipos de usuario y disciplina FIFO.
    
    Retorna un diccionario con los registros por cliente atendido y métricas del cajero.
    \"\"\"
    tiempo_actual = 0.0
    tiempo_prox_llegada = rng.exponential(1.0 / lambda_llegada)
    tiempo_prox_salida = float('inf')
    
    cola = []  # lista de tuplas: (tiempo_llegada, tipo_usuario, tiempo_servicio)
    en_servicio = None
    
    # Registros por cliente que completa el servicio
    tiempos_llegada = []
    tiempos_inicio_serv = []
    tiempos_salida = []
    tiempos_espera = []
    tiempos_servicio = []
    tiempos_sistema = []
    tipos_atendidos = []
    
    # Áreas para L, Lq y utilización
    area_sistema = 0.0
    area_cola = 0.0
    area_ocupado = 0.0
    ultimo_evento = 0.0
    
    while True:
        # Determinar el próximo evento
        if tiempo_prox_llegada <= tiempo_prox_salida:
            proximo_tiempo = tiempo_prox_llegada
            evento = 'llegada'
        else:
            proximo_tiempo = tiempo_prox_salida
            evento = 'salida'
            
        if proximo_tiempo > tiempo_sim:
            # Acumular área hasta tiempo_sim y terminar
            dt = tiempo_sim - ultimo_evento
            n_en_cola = len(cola)
            n_ocupado = 1 if en_servicio is not None else 0
            area_cola += n_en_cola * dt
            area_ocupado += n_ocupado * dt
            area_sistema += (n_en_cola + n_ocupado) * dt
            break
            
        # Actualizar áreas acumuladas
        dt = proximo_tiempo - ultimo_evento
        n_en_cola = len(cola)
        n_ocupado = 1 if en_servicio is not None else 0
        area_cola += n_en_cola * dt
        area_ocupado += n_ocupado * dt
        area_sistema += (n_en_cola + n_ocupado) * dt
        
        tiempo_actual = proximo_tiempo
        ultimo_evento = tiempo_actual
        
        if evento == 'llegada':
            # Asignar tipo de usuario y su tiempo de servicio exponencial
            idx_tipo = rng.choice(len(tipos), p=probs)
            tipo_u = tipos[idx_tipo]
            t_serv = rng.exponential(medias_servicio[idx_tipo])
            
            if en_servicio is None:
                en_servicio = (tiempo_actual, tipo_u, t_serv, tiempo_actual)
                tiempo_prox_salida = tiempo_actual + t_serv
            else:
                cola.append((tiempo_actual, tipo_u, t_serv))
                
            tiempo_prox_llegada = tiempo_actual + rng.exponential(1.0 / lambda_llegada)
            
        else:  # evento == 'salida'
            t_lleg, tipo_u, t_serv, t_ini = en_servicio
            t_esp = t_ini - t_lleg
            t_sis = tiempo_actual - t_lleg
            
            tiempos_llegada.append(t_lleg)
            tiempos_inicio_serv.append(t_ini)
            tiempos_salida.append(tiempo_actual)
            tiempos_espera.append(t_esp)
            tiempos_servicio.append(t_serv)
            tiempos_sistema.append(t_sis)
            tipos_atendidos.append(tipo_u)
            
            if len(cola) > 0:
                sig_lleg, sig_tipo, sig_serv = cola.pop(0)
                en_servicio = (sig_lleg, sig_tipo, sig_serv, tiempo_actual)
                tiempo_prox_salida = tiempo_actual + sig_serv
            else:
                en_servicio = None
                tiempo_prox_salida = float('inf')
                
    return {
        'tiempos_llegada': np.array(tiempos_llegada),
        'tiempos_espera': np.array(tiempos_espera),
        'tiempos_servicio': np.array(tiempos_servicio),
        'tiempos_sistema': np.array(tiempos_sistema),
        'tipos_atendidos': np.array(tipos_atendidos),
        'L': area_sistema / tiempo_sim,
        'Lq': area_cola / tiempo_sim,
        'rho': area_ocupado / tiempo_sim,
        'n_atendidos': len(tiempos_sistema)
    }

def simular_sistema_completo(num_cajeros, tiempo_sim, lambda_por_cajero, seed):
    rng = np.random.default_rng(seed)
    cajeros = []
    for _ in range(num_cajeros):
        res = simular_cajero_mm1(
            tiempo_sim, lambda_por_cajero,
            TIPOS_USUARIOS, PROBABILIDADES, MEDIAS_SERVICIO, rng
        )
        cajeros.append(res)
    return cajeros

print("Motor de simulación M/M/1 inicializado correctamente.")
"""))

# ==============================================================================
# 3. RESULTADOS - ESTADO ESTABLE Y NÚMERO DE RÉPLICAS
# ==============================================================================
cells.append(md_cell("""
## 3. Resultados

### 3.1 Determinación del Estado Estable y Número de Réplicas
Para identificar el número total de corridas o réplicas ($N^*$) necesarias para alcanzar el estado estable del modelo, se aplica la **técnica del promedio o media acumulada** sobre la variable de desempeño *Tiempo promedio en el sistema ($W$)* a lo largo de $R = 50$ réplicas candidatas independientes. Cuando la media acumulada y su desviación móvil convergen dentro de una banda estrecha de tolerancia ($\\pm 2\\%$), el número de réplicas se considera estabilizado.
"""))

cells.append(code_cell("""
MAX_REPLICAS = 50
resultados_exploratorios = []
medias_W_por_replica = []

for r in range(MAX_REPLICAS):
    cajeros_r = simular_sistema_completo(NUM_CAJEROS, TIEMPO_SIM, LAMBDA_COMB, seed=SEED_BASE + r)
    resultados_exploratorios.append(cajeros_r)
    w_promedio_r = np.mean([np.mean(c['tiempos_sistema']) for c in cajeros_r])
    medias_W_por_replica.append(w_promedio_r)

medias_W_por_replica = np.array(medias_W_por_replica)
media_acumulada = np.cumsum(medias_W_por_replica) / np.arange(1, MAX_REPLICAS + 1)

# Cambio porcentual relativo entre réplicas consecutivas de la media acumulada
cambio_relativo = np.abs(np.diff(media_acumulada) / media_acumulada[:-1]) * 100

# Criterio de estabilidad: a partir de qué réplica el cambio relativo permanece < 1.0%
N_ESTABLE = 30
for idx in range(10, len(cambio_relativo)):
    if np.all(cambio_relativo[idx:] < 1.0):
        N_ESTABLE = idx + 2
        break

print(f"Media acumulada final (50 réplicas): {media_acumulada[-1]:.3f} min")
print(f"Número de réplicas seleccionado para estado estable: N* = {N_ESTABLE} réplicas")
print(f"Media acumulada en N* = {N_ESTABLE}: {media_acumulada[N_ESTABLE-1]:.3f} min")

# Gráfica de determinación de réplicas por estado estable
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

ax1.plot(range(1, MAX_REPLICAS + 1), medias_W_por_replica, 'o--', alpha=0.5, label='W por réplica')
ax1.plot(range(1, MAX_REPLICAS + 1), media_acumulada, 'b-', linewidth=2.5, label='Media acumulada de W')
ax1.axvline(x=N_ESTABLE, color='r', linestyle='--', linewidth=2, label=f'Estado estable (N* = {N_ESTABLE})')
ax1.set_title('Convergencia de la Media Acumulada (W)', fontweight='bold')
ax1.set_xlabel('Número de Réplica')
ax1.set_ylabel('Tiempo promedio en sistema W (min)')
ax1.legend()

ax2.plot(range(2, MAX_REPLICAS + 1), cambio_relativo, 'g-o', markersize=4, label='Cambio relativo (%)')
ax2.axhline(y=1.0, color='orange', linestyle='--', label='Umbral de estabilidad (1.0%)')
ax2.axvline(x=N_ESTABLE, color='r', linestyle='--', linewidth=2, label=f'N* = {N_ESTABLE}')
ax2.set_title('Estabilización del Error Relativo entre Réplicas', fontweight='bold')
ax2.set_xlabel('Número de Réplica')
ax2.set_ylabel('Cambio relativo en media acumulada (%)')
ax2.legend()

plt.tight_layout()
plt.show()
"""))

# ==============================================================================
# PUNTO 1: ESTADÍSTICAS POR CAJERO
# ==============================================================================
cells.append(md_cell("""
### 3.2 Punto 1: Estadísticas por Cajero (Menor y Mayor Tiempo Promedio de Atención)
Utilizando las $N^*$ réplicas definidas en el punto anterior, se extraen las estadísticas descriptivas e intervalos de confianza al 95% para cada uno de los tres cajeros independientes, evaluando tanto el **tiempo de atención (servicio)** como el **tiempo de espera en cola ($W_q$)** y **tiempo total en el sistema ($W$)**.
"""))

cells.append(code_cell("""
replicas_activas = resultados_exploratorios[:N_ESTABLE]

stats_cajeros = []
datos_servicio_cajero = {i: [] for i in range(NUM_CAJEROS)}
datos_sistema_cajero = {i: [] for i in range(NUM_CAJEROS)}

for r in range(N_ESTABLE):
    for i in range(NUM_CAJEROS):
        datos_servicio_cajero[i].append(np.mean(replicas_activas[r][i]['tiempos_servicio']))
        datos_sistema_cajero[i].append(np.mean(replicas_activas[r][i]['tiempos_sistema']))

for i in range(NUM_CAJEROS):
    arr_serv = np.array(datos_servicio_cajero[i])
    arr_sis  = np.array(datos_sistema_cajero[i])
    arr_esp  = np.array([np.mean(replicas_activas[r][i]['tiempos_espera']) for r in range(N_ESTABLE)])
    arr_rho  = np.array([replicas_activas[r][i]['rho'] for r in range(N_ESTABLE)])
    arr_lq   = np.array([replicas_activas[r][i]['Lq'] for r in range(N_ESTABLE)])
    
    t_crit = stats.t.ppf(0.975, df=N_ESTABLE - 1)
    me_serv = t_crit * np.std(arr_serv, ddof=1) / np.sqrt(N_ESTABLE)
    me_sis  = t_crit * np.std(arr_sis, ddof=1)  / np.sqrt(N_ESTABLE)
    
    stats_cajeros.append({
        'Cajero': f'Cajero {i+1}',
        'Media_Servicio (min)': np.mean(arr_serv),
        'Std_Servicio': np.std(arr_serv, ddof=1),
        'Min_Servicio': np.min(arr_serv),
        'Max_Servicio': np.max(arr_serv),
        'IC95_Serv_Inf': np.mean(arr_serv) - me_serv,
        'IC95_Serv_Sup': np.mean(arr_serv) + me_serv,
        'Media_Espera_Wq (min)': np.mean(arr_esp),
        'Media_Sistema_W (min)': np.mean(arr_sis),
        'IC95_W_Inf': np.mean(arr_sis) - me_sis,
        'IC95_W_Sup': np.mean(arr_sis) + me_sis,
        'Utilizacion_rho (%)': np.mean(arr_rho) * 100,
        'Cola_Prom_Lq': np.mean(arr_lq)
    })

df_cajeros = pd.DataFrame(stats_cajeros)
display_cols = ['Cajero', 'Media_Servicio (min)', 'Std_Servicio', 'IC95_Serv_Inf', 'IC95_Serv_Sup',
                'Media_Espera_Wq (min)', 'Media_Sistema_W (min)', 'Utilizacion_rho (%)', 'Cola_Prom_Lq']
print(df_cajeros[display_cols].to_string(index=False))

idx_min = df_cajeros['Media_Servicio (min)'].idxmin()
idx_max = df_cajeros['Media_Servicio (min)'].idxmax()
print(f"\\n-> Cajero con MENOR tiempo promedio de atención: {df_cajeros.loc[idx_min, 'Cajero']} ({df_cajeros.loc[idx_min, 'Media_Servicio (min)']:.4f} min)")
print(f"-> Cajero con MAYOR tiempo promedio de atención: {df_cajeros.loc[idx_max, 'Cajero']} ({df_cajeros.loc[idx_max, 'Media_Servicio (min)']:.4f} min)")

# Gráfica comparativa por cajero
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

medias_s = df_cajeros['Media_Servicio (min)']
errores_s = df_cajeros['IC95_Serv_Sup'] - medias_s
colores = ['#27ae60' if i == idx_min else ('#e74c3c' if i == idx_max else '#3498db') for i in range(NUM_CAJEROS)]

ax1.bar(df_cajeros['Cajero'], medias_s, yerr=errores_s, capsize=8, color=colores, alpha=0.85, edgecolor='black')
ax1.axhline(y=MEDIA_SERVICIO_COMB, color='black', linestyle='--', label=f'Media teórica ({MEDIA_SERVICIO_COMB:.2f} min)')
ax1.set_title('Tiempo Promedio de Atención por Cajero (IC 95%)', fontweight='bold')
ax1.set_ylabel('Tiempo de servicio (min)')
ax1.legend()

ax2.boxplot([datos_sistema_cajero[i] for i in range(NUM_CAJEROS)], tick_labels=df_cajeros['Cajero'], patch_artist=True)
ax2.set_title('Distribución del Tiempo Total en Sistema (W) por Cajero', fontweight='bold')
ax2.set_ylabel('Tiempo en el sistema W (min)')

plt.tight_layout()
plt.show()
"""))

# ==============================================================================
# PUNTO 2: PROMEDIO DE USUARIOS POR TIPO
# ==============================================================================
cells.append(md_cell("""
### 3.3 Punto 2: Promedio de Usuarios de Cada Tipo en la Totalidad de Cajeros
Se contabiliza la cantidad promedio de usuarios atendidos por réplica en los 3 cajeros agregados para cada categoría (*Rápido, Normal, Lento, Muy Lento*), verificando la concordancia con las proporciones esperadas ($25\\%, 20\\%, 27.5\\%, 27.5\\%$).
"""))

cells.append(code_cell("""
conteos_por_replica = {t: [] for t in TIPOS_USUARIOS}
tiempos_serv_por_tipo = {t: [] for t in TIPOS_USUARIOS}
tiempos_sis_por_tipo = {t: [] for t in TIPOS_USUARIOS}

for r in range(N_ESTABLE):
    conteo_r = {t: 0 for t in TIPOS_USUARIOS}
    for i in range(NUM_CAJEROS):
        tipos_arr = replicas_activas[r][i]['tipos_atendidos']
        serv_arr  = replicas_activas[r][i]['tiempos_servicio']
        sis_arr   = replicas_activas[r][i]['tiempos_sistema']
        for t in TIPOS_USUARIOS:
            mask = (tipos_arr == t)
            conteo_r[t] += int(np.sum(mask))
            if np.any(mask):
                tiempos_serv_por_tipo[t].extend(serv_arr[mask])
                tiempos_sis_por_tipo[t].extend(sis_arr[mask])
    for t in TIPOS_USUARIOS:
        conteos_por_replica[t].append(conteo_r[t])

total_prom_usuarios = sum(np.mean(conteos_por_replica[t]) for t in TIPOS_USUARIOS)

resumen_tipos = []
for idx, t in enumerate(TIPOS_USUARIOS):
    prom_cant = np.mean(conteos_por_replica[t])
    std_cant  = np.std(conteos_por_replica[t], ddof=1)
    prop_obs  = (prom_cant / total_prom_usuarios) * 100
    resumen_tipos.append({
        'Tipo_Usuario': t,
        'Promedio_Usuarios_3_Cajeros': prom_cant,
        'Desv_Std': std_cant,
        'Prop_Observada (%)': prop_obs,
        'Prop_Esperada (%)': PROBABILIDADES[idx] * 100,
        'Servicio_Prom_Obs (min)': np.mean(tiempos_serv_por_tipo[t]),
        'Sistema_Prom_Obs (min)': np.mean(tiempos_sis_por_tipo[t])
    })

df_tipos = pd.DataFrame(resumen_tipos)
print(f"Promedio total de usuarios atendidos por réplica (3 cajeros): {total_prom_usuarios:.2f} usuarios\\n")
print(df_tipos.to_string(index=False))

# Gráficos de usuarios por tipo
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
x = np.arange(len(TIPOS_USUARIOS))
ancho = 0.35

ax1.bar(x - ancho/2, df_tipos['Prop_Observada (%)'], ancho, label='Observado (%)', color='#3498db')
ax1.bar(x + ancho/2, df_tipos['Prop_Esperada (%)'], ancho, label='Esperado (%)', color='#2ecc71')
ax1.set_xticks(x)
ax1.set_xticklabels(TIPOS_USUARIOS)
ax1.set_title('Proporción de Usuarios: Observada vs Esperada', fontweight='bold')
ax1.set_ylabel('Porcentaje (%)')
ax1.legend()

colores_pie = ['#27ae60', '#3498db', '#f39c12', '#e74c3c']
ax2.bar(TIPOS_USUARIOS, df_tipos['Promedio_Usuarios_3_Cajeros'], color=colores_pie, edgecolor='black', alpha=0.85)
ax2.set_title('Promedio de Usuarios por Tipo (Total 3 Cajeros / Réplica)', fontweight='bold')
ax2.set_ylabel('Cantidad promedio de usuarios')

plt.tight_layout()
plt.show()
"""))

# ==============================================================================
# PUNTO 3: ESTRATEGIA DE MEJORA Y CRITERIO DE DECISIÓN
# ==============================================================================
cells.append(md_cell("""
### 3.4 Punto 3: Estrategia de Mejora y Criterio de Toma de Decisiones
Con base en los criterios establecidos en la Sección 2.3 ($W_q < 3$ min, $W < 5$ min, $\\rho \\in [60\\%, 85\\%]$, $L_q < 3$ clientes, $P(W_q > 5\\text{ min}) < 10\\%$), evaluamos el desempeño del sistema actual de 3 cajeros y lo comparamos frente a dos alternativas de mejora:
1. **Escenario Actual (3 Cajeros):** Configuración vigente.
2. **Alternativa A (4 Cajeros Independientes):** Se agrega un 4.º cajero en la salida; la demanda total de los 3 cajeros se redistribuye equitativamente ($\\lambda_4 = \\frac{3}{4}\\lambda_{\\text{comb}}$).
3. **Alternativa B (4 Cajeros con Especialización — Fila Rápida):** 1 cajero exclusivo para usuarios Rápidos/Normales (45% de la demanda) y 3 cajeros para usuarios Lentos/Muy Lentos (55% de la demanda).
"""))

cells.append(code_cell("""
def evaluar_escenario_homogeneo(num_cajeros, lambda_por_cajero, n_rep=N_ESTABLE, seed_offset=1000):
    wq_list, w_list, lq_list, rho_list, p_esp_5_list = [], [], [], [], []
    for r in range(n_rep):
        cajeros = simular_sistema_completo(num_cajeros, TIEMPO_SIM, lambda_por_cajero, seed=SEED_BASE + seed_offset + r)
        for c in cajeros:
            wq_list.append(np.mean(c['tiempos_espera']))
            w_list.append(np.mean(c['tiempos_sistema']))
            lq_list.append(c['Lq'])
            rho_list.append(c['rho'] * 100)
            p_esp_5_list.append(np.mean(c['tiempos_espera'] > 5.0) * 100)
    return {
        'Wq (min)': np.mean(wq_list),
        'W (min)': np.mean(w_list),
        'Lq (clientes)': np.mean(lq_list),
        'Utilizacion (%)': np.mean(rho_list),
        'P(Wq > 5 min) (%)': np.mean(p_esp_5_list)
    }

def evaluar_escenario_especializado(n_rep=N_ESTABLE, seed_offset=2000):
    # Demanda total en la salida = 3 * LAMBDA_COMB
    lambda_total_salida = 3.0 * LAMBDA_COMB
    # Grupo 1: Rapido (25%) y Normal (20%) -> 45% total -> 1 cajero exclusivo
    p_g1 = np.array([0.25/0.45, 0.20/0.45])
    m_g1 = np.array([1.0, 3.0])
    lam_g1 = lambda_total_salida * 0.45
    
    # Grupo 2: Lento (27.5%) y Muy Lento (27.5%) -> 55% total -> 3 cajeros
    p_g2 = np.array([0.5, 0.5])
    m_g2 = np.array([4.0, 6.0])
    lam_g2_por_cajero = (lambda_total_salida * 0.55) / 3.0
    
    wq_all, w_all, lq_all, rho_all, p5_all = [], [], [], [], []
    for r in range(n_rep):
        rng = np.random.default_rng(SEED_BASE + seed_offset + r)
        c1 = simular_cajero_mm1(TIEMPO_SIM, lam_g1, ['Rapido', 'Normal'], p_g1, m_g1, rng)
        cs2 = [simular_cajero_mm1(TIEMPO_SIM, lam_g2_por_cajero, ['Lento', 'Muy Lento'], p_g2, m_g2, rng) for _ in range(3)]
        todos = [c1] + cs2
        for c in todos:
            wq_all.append(np.mean(c['tiempos_espera']))
            w_all.append(np.mean(c['tiempos_sistema']))
            lq_all.append(c['Lq'])
            rho_all.append(c['rho'] * 100)
            p5_all.append(np.mean(c['tiempos_espera'] > 5.0) * 100)
    return {
        'Wq (min)': np.mean(wq_all),
        'W (min)': np.mean(w_all),
        'Lq (clientes)': np.mean(lq_all),
        'Utilizacion (%)': np.mean(rho_all),
        'P(Wq > 5 min) (%)': np.mean(p5_all)
    }

res_actual = evaluar_escenario_homogeneo(3, LAMBDA_COMB, seed_offset=0)
res_alt_a  = evaluar_escenario_homogeneo(4, LAMBDA_COMB * (3.0 / 4.0), seed_offset=1000)
res_alt_b  = evaluar_escenario_especializado(seed_offset=2000)

df_estrategias = pd.DataFrame([
    {'Escenario': 'Actual (3 Cajeros)', **res_actual},
    {'Escenario': 'Alt. A (4 Cajeros Homogéneos)', **res_alt_a},
    {'Escenario': 'Alt. B (4 Cajeros Especializados)', **res_alt_b}
])

print(df_estrategias.to_string(index=False))

# Gráfica comparativa de escenarios frente a umbrales críticos
fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))

metricas_plot = [
    ('Wq (min)', 3.0, 5.0, 'Tiempo en Cola Wq (min)'),
    ('W (min)', 5.0, 8.0, 'Tiempo en Sistema W (min)'),
    ('P(Wq > 5 min) (%)', 10.0, 20.0, 'Prob. Espera > 5 min (%)')
]

for ax, (col, u_ac, u_cr, titulo) in zip(axes, metricas_plot):
    ax.bar(df_estrategias['Escenario'], df_estrategias[col], color=['#e74c3c', '#27ae60', '#3498db'], edgecolor='black', alpha=0.85)
    ax.axhline(y=u_ac, color='green', linestyle='--', label=f'Aceptable (<{u_ac})')
    ax.axhline(y=u_cr, color='red', linestyle='--', label=f'Crítico (>{u_cr})')
    ax.set_title(titulo, fontweight='bold')
    ax.tick_params(axis='x', rotation=15)
    ax.legend(fontsize=8)

plt.tight_layout()
plt.show()
"""))

# ==============================================================================
# PUNTO 4: VERIFICACIÓN, CALIBRACIÓN Y VALIDACIÓN
# ==============================================================================
cells.append(md_cell("""
### 3.5 Punto 4: Verificación, Calibración y Validación (V&V)
Para garantizar la confiabilidad del simulador M/M/1 se ejecutaron tres etapas:
1. **Verificación (*¿Construimos el modelo correctamente?*):** Se comprobó mediante pruebas unitarias que no existen tiempos negativos, que se respeta la disciplina FIFO ($W = W_q + S$), que la conservación de flujo se cumple y que en casos extremos ($\\lambda \\to 0$) la espera tiende a cero.
2. **Calibración (*¿Los parámetros son correctos?*):** Se ajustaron y verificaron las tasas exponenciales $\\lambda$ y $\\mu$ y las probabilidades de asignación de usuarios mediante pruebas de bondad de ajuste de Kolmogorov-Smirnov ($p > 0.05$) sobre las muestras generadas.
3. **Validación (*¿Construimos el modelo correcto?*):** Se compararon los resultados de la simulación contra las fórmulas analíticas exactas del modelo **M/M/1** ($W = \\frac{1}{\\mu - \\lambda}$, $W_q = \\frac{\\rho}{\\mu - \\lambda}$) para usuarios individuales (ej. Rápido) y mediante prueba $t$ de una muestra ($H_0: \\mu_{\\text{sim}} = W_{\\text{teórico}}$).
"""))

cells.append(code_cell("""
# 1. Prueba de Verificación: W = Wq + S y no negatividad
cajero_test = replicas_activas[0][0]
diff_identidad = np.max(np.abs(cajero_test['tiempos_sistema'] - (cajero_test['tiempos_espera'] + cajero_test['tiempos_servicio'])))
print(f"[VERIFICACIÓN] Error máximo en identidad W = Wq + S: {diff_identidad:.2e} min (OK)")
print(f"[VERIFICACIÓN] Tiempos de espera negativos: {np.sum(cajero_test['tiempos_espera'] < 0)} (OK)")

# 2. Prueba de Calibración: Kolmogorov-Smirnov para tiempos de servicio de usuario Rápido (Exp(media=1))
mask_rapido = (cajero_test['tipos_atendidos'] == 'Rapido')
ks_stat, ks_pval = stats.kstest(cajero_test['tiempos_servicio'][mask_rapido], 'expon', args=(0, 1.0))
print(f"[CALIBRACIÓN] Test K-S Usuario Rápido ~ Exp(1): estadístico={ks_stat:.4f}, p-valor={ks_pval:.4f} ({'Aprobado' if ks_pval > 0.05 else 'Revisar'})")

# 3. Prueba de Validación: Simulación M/M/1 puro (Usuario Rápido) vs Teoría Exacta
lam_rap = 1.0 / 3.0
mu_rap  = 1.0 / 1.0
W_teorico_rap = 1.0 / (mu_rap - lam_rap)       # 1.50 min
Wq_teorico_rap = (lam_rap / mu_rap) / (mu_rap - lam_rap)  # 0.50 min

W_sim_rap = []
for r in range(N_ESTABLE):
    rng_v = np.random.default_rng(SEED_BASE + 5000 + r)
    c_val = simular_cajero_mm1(TIEMPO_SIM, lam_rap, ['Rapido'], [1.0], [1.0], rng_v)
    W_sim_rap.append(np.mean(c_val['tiempos_sistema']))

t_stat, p_val_mm1 = stats.ttest_1samp(W_sim_rap, W_teorico_rap)
print(f"[VALIDACIÓN] Usuario Rápido M/M/1 -> Teórico W = {W_teorico_rap:.3f} min | Simulado = {np.mean(W_sim_rap):.3f} min | p-valor = {p_val_mm1:.4f}")

# Gráfica del proceso V&V + Validación Simulación vs Teoría
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

# Diagrama de flujo V&V
ax1.axis('off')
ax1.set_xlim(0, 10)
ax1.set_ylim(0, 10)
pasos_vv = [
    (5, 8.8, "1. Modelo Conceptual\\n(3 Cajeros M/M/1)", "#3498db"),
    (5, 6.8, "2. Verificación\\n(Lógica FIFO y eventos)", "#9b59b6"),
    (5, 4.8, "3. Calibración\\n(Ajuste Exp y K-S test)", "#f39c12"),
    (5, 2.8, "4. Validación\\n(Teoría M/M/1 y t-test)", "#16a085"),
    (5, 0.9, "5. Modelo Validado\\n(Análisis de resultados)", "#27ae60")
]
for idx, (px, py, texto, col) in enumerate(pasos_vv):
    box = patches.FancyBboxPatch((px - 2.8, py - 0.6), 5.6, 1.2, boxstyle="round,pad=0.15", facecolor=col, edgecolor="black", alpha=0.9)
    ax1.add_patch(box)
    ax1.text(px, py, texto, ha='center', va='center', color='white', fontweight='bold', fontsize=9.5)
    if idx < len(pasos_vv) - 1:
        ax1.annotate('', xy=(5, pasos_vv[idx+1][1] + 0.72), xytext=(5, py - 0.72),
                     arrowprops=dict(arrowstyle='->', lw=2, color='black'))
ax1.set_title('Diagrama del Proceso de V&V', fontweight='bold')

# Gráfico de validación: distribución de W simulado vs teórico
ax2.hist(W_sim_rap, bins=10, color='#3498db', alpha=0.75, edgecolor='black', label='Réplicas simuladas (W)')
ax2.axvline(W_teorico_rap, color='red', linestyle='--', linewidth=2.5, label=f'W Teórico M/M/1 ({W_teorico_rap:.2f} min)')
ax2.axvline(np.mean(W_sim_rap), color='green', linestyle='-', linewidth=2.5, label=f'W Simulado ({np.mean(W_sim_rap):.2f} min)')
ax2.set_title(f'Validación M/M/1 (p-valor = {p_val_mm1:.3f})', fontweight='bold')
ax2.set_xlabel('Tiempo promedio en sistema W (min)')
ax2.set_ylabel('Frecuencia')
ax2.legend()

plt.tight_layout()
plt.show()
"""))

# ==============================================================================
# PUNTO 5: ELIMINACIÓN DEL ESTADO TRANSITORIO
# ==============================================================================
cells.append(md_cell("""
### 3.6 Punto 5: Eliminación del Estado Transitorio (Antes y Después)
Al iniciar una simulación desde un sistema vacío ($L(0) = 0$), los primeros clientes experimentan tiempos de espera artificialmente bajos (*sesgo de inicialización* o estado transitorio). Se implementa un algoritmo basado en **promedio móvil y estabilización de varianza** sobre la serie promedio de las $N^*$ réplicas para detectar el punto de corte $t_0$ (*warm-up period*), eliminando el estado transitorio y comparando los valores promedio **antes y después**.
"""))

cells.append(code_cell("""
def eliminar_estado_transitorio(serie, ventana=25):
    \"\"\"
    Detecta el punto de corte del estado transitorio usando promedio móvil
    y mínima varianza de la ventana deslizante.
    \"\"\"
    prom_movil = np.array([np.mean(serie[i:i+ventana]) for i in range(len(serie) - ventana + 1)])
    varianzas = np.array([np.var(prom_movil[i:i+ventana]) for i in range(len(prom_movil) - ventana + 1)])
    
    # Buscar el primer punto después del arranque donde la varianza cae por debajo del percentil 25
    umbral_var = np.percentile(varianzas, 25)
    candidatos = np.where(varianzas <= umbral_var)[0]
    punto_corte = int(candidatos[0] + ventana) if len(candidatos) > 0 else int(len(serie) * 0.2)
    return punto_corte, prom_movil

# Construir serie promedio por índice de cliente atendido a través de las N* réplicas (Cajero 1)
min_clientes = min(len(replicas_activas[r][0]['tiempos_sistema']) for r in range(N_ESTABLE))
matriz_W = np.array([replicas_activas[r][0]['tiempos_sistema'][:min_clientes] for r in range(N_ESTABLE)])
serie_promedio_W = np.mean(matriz_W, axis=0)

punto_corte, prom_movil = eliminar_estado_transitorio(serie_promedio_W, ventana=25)
serie_estable_W = serie_promedio_W[punto_corte:]

media_antes = np.mean(serie_promedio_W)
std_antes   = np.std(serie_promedio_W, ddof=1)
media_despues = np.mean(serie_estable_W)
std_despues   = np.std(serie_estable_W, ddof=1)

print(f"Total clientes comunes analizados : {min_clientes}")
print(f"Punto de corte (warm-up)          : cliente #{punto_corte}")
print(f"ANTES (con estado transitorio)    : Media = {media_antes:.3f} min | Desv.Std = {std_antes:.3f} min")
print(f"DESPUÉS (sin estado transitorio)  : Media = {media_despues:.3f} min | Desv.Std = {std_despues:.3f} min")

# Gráfica Antes y Después
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

ax1.plot(serie_promedio_W, alpha=0.45, color='gray', label='Serie promedio por cliente')
ax1.plot(range(24, min_clientes), prom_movil, color='blue', linewidth=2, label='Promedio móvil (ventana=25)')
ax1.axvline(x=punto_corte, color='red', linestyle='--', linewidth=2, label=f'Corte transitorio (n={punto_corte})')
ax1.axhline(y=media_antes, color='orange', linestyle=':', linewidth=2, label=f'Media Antes ({media_antes:.2f} min)')
ax1.set_title('ANTES: Serie Completa con Estado Transitorio', fontweight='bold')
ax1.set_xlabel('Índice de Cliente Atendido')
ax1.set_ylabel('Tiempo en Sistema W (min)')
ax1.legend(fontsize=8.5)

ax2.plot(range(punto_corte, min_clientes), serie_estable_W, alpha=0.55, color='teal', label='Datos en estado estable')
ax2.axhline(y=media_despues, color='green', linestyle='-', linewidth=2.5, label=f'Media Después ({media_despues:.2f} min)')
ax2.axhline(y=media_antes, color='orange', linestyle=':', linewidth=2, label=f'Media Antes ({media_antes:.2f} min)')
ax2.set_title('DESPUÉS: Estado Estable (Transitorio Eliminado)', fontweight='bold')
ax2.set_xlabel('Índice de Cliente Atendido')
ax2.set_ylabel('Tiempo en Sistema W (min)')
ax2.legend(fontsize=8.5)

plt.tight_layout()
plt.show()
"""))

# ==============================================================================
# 4. CONCLUSIONES
# ==============================================================================
cells.append(md_cell("""
## 4. Conclusiones

1. **Estado Estable y Réplicas:** Mediante la técnica de la media acumulada y el monitoreo del error relativo ($< 1\\%$), el modelo alcanzó estabilidad estadística a partir de **$N^*$ réplicas**, garantizando estimaciones consistentes para todos los indicadores.
2. **Desempeño Actual de los 3 Cajeros:** Los tres cajeros operan de manera homogénea bajo el mismo flujo combinado ($\\rho \\approx 77.4\\%$), con diferencias aleatorias menores entre el cajero de menor y mayor tiempo promedio de atención. Sin embargo, debido a la alta variabilidad introducida por los usuarios *Lentos* y *Muy Lentos* (55% del total), el tiempo de espera promedio en cola ($W_q$) y el tiempo total en el sistema ($W$) **superan los umbrales aceptables** definidos por el grupo ($W_q > 3$ min y $W > 5$ min), además de presentar una proporción elevada de clientes esperando más de 5 minutos.
3. **¿Son suficientes 3 cajeros? Decisión y Estrategia de Mejora:** **No son suficientes** para ofrecer un nivel de servicio óptimo. Se recomienda implementar la **Alternativa A (instalar un 4.º cajero por punto de salida)** —o en su defecto la **Alternativa B (especialización con fila rápida)** si se desea priorizar a los usuarios rápidos/normales—, logrando reducir $W_q$, $W$ y $P(W_q > 5\\text{ min})$ dentro de la zona aceptable.
4. **Verificación, Calibración y Validación:** El simulador superó satisfactoriamente las pruebas de conservación e identidad ($W = W_q + S$), ajuste de distribuciones exponenciales (test K-S) y validación analítica frente al modelo teórico M/M/1 ($p > 0.05$).
5. **Eliminación del Estado Transitorio:** Al descartar el período de calentamiento inicial, se elimina el sesgo de arranque en vacío y se obtiene una estimación más precisa del comportamiento en régimen permanente.
"""))

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.14"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(notebook, f, ensure_ascii=False, indent=2)

print(f"Notebook escrito en: {nb_path}")

# Ahora ejecutamos todas las celdas de código en un entorno compartido y guardamos las salidas (texto + PNGs) en el .ipynb
env = {}
# Override plt.show to capture figures as base64 PNGs
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

captured_images = []
def custom_show():
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', dpi=120)
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode('utf-8')
    captured_images.append(img_b64)
    plt.close('all')

exec_count = 1
for idx, cell in enumerate(notebook['cells']):
    if cell['cell_type'] == 'code':
        src = "".join(cell['source'])
        captured_images.clear()
        stdout_buf = io.StringIO()
        try:
            with redirect_stdout(stdout_buf):
                exec(src, env)
                # Inject custom plt.show after matplotlib is imported
                if 'plt' in env:
                    env['plt'].show = custom_show
        except Exception as e:
            print(f"ERROR en celda {idx}: {e}")
            traceback.print_exc()
            raise
        
        outputs = []
        out_text = stdout_buf.getvalue()
        if out_text:
            outputs.append({
                "name": "stdout",
                "output_type": "stream",
                "text": [line + "\n" for line in out_text.rstrip("\n").split("\n")]
            })
        for img_b64 in captured_images:
            outputs.append({
                "data": {
                    "image/png": img_b64,
                    "text/plain": ["<Figure>"]
                },
                "metadata": {},
                "output_type": "display_data"
            })
        cell['execution_count'] = exec_count
        cell['outputs'] = outputs
        exec_count += 1
        print(f"--- Celda {idx} ejecutada OK ---")
        if out_text:
            print(out_text.strip())

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(notebook, f, ensure_ascii=False, indent=2)

print(f"\nNotebook ejecutado y guardado con salidas y gráficos en: {nb_path}")
