# Configuración de Redis con Docker y Flask

## Creamos el contenedor

``` bash
docker run --name redis -p 6379:6379 -d redis
```

e3a113aa318a9e2ffda0092a7eb5426a18b869deee4298448ec4f0461d0c64b4  
este es el hash del contenedor

flags:  
`--name redis` → el nombre del contenedor
`-p 6379:6379` → expone el puerto de Redis a la máquina local\  
-p → expone redis a la pc  
`-d` → ejecuta el contenedor en segundo plano\
redis → es la imagen  

---

### Verificamos con

``` bash
docker ps
```

Salida esperada:

``` bash
CONTAINER ID   IMAGE   COMMAND                  CREATED          STATUS          PORTS                    NAMES
e3a113aa318a   redis   "docker-entrypoint.s…"   30 seconds ago   Up 29 seconds   0.0.0.0:6379->6379/tcp   redis
```

---

probamos entrando al contenedor con el comando:

``` bash
docker exec -it redis redis-cli
```

Dentro del CLI:

``` bash
PING
```

Respuesta esperada:

``` bash
PONG
```

---

## Una vez que lo creamos

- Para detener el contenedor:

``` bash
docker stop redis
```

-Iniciar nuevamente:

``` bash
docker start redis
```

---

- luego como opte por trabajar con flask, activamos el entorno virtual

## Configuración del entorno con Flask

### Crear entorno virtual

``` bash
python -m venv venv
```

### Activar entorno (uso Windows)

``` bash
venv\Scripts\activate
```

---

## Instalación de dependencias

- instalamos flask y redis

``` bash
pip install flask redis
```

---

## Variables de entorno

- configuramos las variables de entorno en PowerShell:

``` bash
$env:FLASK_APP="app.py"
$env:FLASK_ENV="development"
```

- que le decimos a flask que archivo ejecutar y en modo desarrollo  

---

## Ejecutamos la aplicación

``` bash
flask run
```

## Ver estado de reservas en Redis

Primero entramos al contenedor de Redis con:

docker exec -it redis redis-cli

esto nos abre la consola de redis

---

para ver todas las claves guardadas usamos:

KEYS *

esto nos muestra todas las reservas guardadas, por ejemplo:

reserva:1  
reserva:2  

---

para ver una reserva en particular usamos:

GET reserva:1

esto funciona si guardamos los datos como string, por ejemplo:

reserva:1 → reservado

---

si usamos hash (que es mejor para guardar mas datos), usamos:

HGETALL reserva:1

y nos devuelve algo como:

estado → reservado  
usuario → camilo  

---

si solo queremos ver el estado:

HGET reserva:1 estado

---

tambien podemos filtrar todas las reservas con:

KEYS reserva:*

---

para ver todo lo que pasa en redis en tiempo real usamos:

MONITOR

esto sirve para debug porque muestra todas las operaciones

---

nota:

si no aparece nada puede ser que no haya datos o que estemos usando otra key

tambien se puede limpiar todo con:

FLUSHALL

pero esto borra todo asi que usar con cuidado

![alt text](image.png)