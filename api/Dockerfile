# Imagen base: Python 3.13, la misma versión que usamos en la computadora.
FROM python:3.13-slim

# Carpeta de trabajo dentro del contenedor. Todo lo que sigue ocurre acá.
WORKDIR /app

# Se copian primero las librerías y se instalan.
# Si el código cambia y este archivo no, Docker reutiliza este paso y no reinstala todo.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Después se copia el resto del proyecto.
COPY . .

# Al encender el contenedor, corre el programa.
CMD ["python", "main.py"]
