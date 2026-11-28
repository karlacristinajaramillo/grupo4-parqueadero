# Solución de un Problema de Parqueaderos — C.C. Supercentro

**Actividad Didáctica 2 – Módulo 4 (Simulación)**  
**Institución Universitaria Digital de Antioquia** · Curso: *Simulación (PREICA2602B020045)*  
**Docente:** Julián Andrés Loaiza  

**Integrantes (Grupo 4 – EA 4):**
- Daniel Esteban Hincapié Escobar
- Edwin Fernando López Osorio
- Karla Cristina Jaramillo Sepúlveda

---

## Descripción del Problema
El Centro Comercial Supercentro cuenta con **tres cajeros automáticos independientes** en cada punto de salida para el pago de parqueadero, operados bajo filas independientes (FIFO) sin cambio de fila ni deserción. Debido a que el **55 %** de los usuarios presentan perfiles de interacción *Lento* o *Muy Lento*, se modela cada cajero como una cola **M/M/1** mediante **Simulación de Eventos Discretos en Python** para evaluar si tres cajeros son suficientes o si se requiere ampliar la capacidad.

## Estructura del Repositorio
```text
├── Grupo_4_EA_4_problemaParqueadero.ipynb   # Notebook principal con simulación, análisis y gráficas
├── generar_notebook.py                      # Script reproductor que genera y ejecuta el notebook
├── requirements.txt                         # Dependencias de Python necesarias
├── .gitignore                               # Exclusiones (presentaciones, Word, temporales)
└── README.md                                # Documentación del proyecto
```

## Cómo Ejecutar Localmente

1. Clonar el repositorio:
   ```bash
   git clone <URL-DE-TU-REPOSITORIO>
   cd parqueadero_supercentro
   ```

2. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

3. Abrir y ejecutar el notebook:
   ```bash
   jupyter notebook Grupo_4_EA_4_problemaParqueadero.ipynb
   ```
   *(O ejecutar directamente `python generar_notebook.py` para regenerar y correr todas las celdas).*

## Principales Resultados
- **Estado estable:** Alcanzado en **$N^* = 47$ réplicas** ($W_{\text{acum}} = 18{,}017\text{ min}$, cambio relativo $< 1{,}0\%$).
- **Desempeño por cajero:** Menor tiempo promedio de atención en **Cajero 2** ($3{,}5516\text{ min}$) y mayor en **Cajero 1** ($3{,}6851\text{ min}$).
- **Usuarios atendidos:** Promedio de **$956{,}87$ usuarios/réplica** (24,90 % Rápido, 20,15 % Normal, 27,61 % Lento, 27,33 % Muy Lento).
- **Diagnóstico y mejora:** Con 3 cajeros la espera promedio en cola es $W_q = 14{,}42\text{ min}$ (insuficiente). Agregar un 4.º cajero reduce $W_q$ en un **56 %** (homogéneo) o **57,6 %** (especializado con fila rápida).
- **V&V y estado transitorio:** Validado contra teoría M/M/1 ($p = 0{,}7907$) y calibrado con prueba K-S ($p = 0{,}9468$); corte de *warm-up* detectado en el cliente **#73**.
