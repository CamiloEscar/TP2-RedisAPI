from flask import Flask, render_template, request
import redis, json, os
from datetime import datetime, timedelta

app = Flask(__name__)

redis_host = os.environ.get("REDIS_HOST", "localhost")
redis_port = int(os.environ.get("REDIS_PORT", 6379))

red = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)

EPISODES_KEY = 'mandalorian:episodes'

episodes_data = {
    "The Mandalorian Season 1": [
        {"number": 1, "title": "Chapter 1: The Mandalorian"},
        {"number": 2, "title": "Chapter 2: The Child"},
        {"number": 3, "title": "Chapter 3: The Sin"},
        {"number": 4, "title": "Chapter 4: Sanctuary"},
        {"number": 5, "title": "Chapter 5: The Gunslinger"},
        {"number": 6, "title": "Chapter 6: The Prisoner"},
        {"number": 7, "title": "Chapter 7: The Reckoning"},
        {"number": 8, "title": "Chapter 8: Redemption"}
    ],
    "The Mandalorian Season 2": [
        {"number": 1, "title": "Chapter 9: The Marshal"},
        {"number": 2, "title": "Chapter 10: The Passenger"},
        {"number": 3, "title": "Chapter 11: The Heiress"},
        {"number": 4, "title": "Chapter 12: The Siege"},
        {"number": 5, "title": "Chapter 13: The Jedi"},
        {"number": 6, "title": "Chapter 14: The Tragedy"},
        {"number": 7, "title": "Chapter 15: The Believer"},
        {"number": 8, "title": "Chapter 16: The Rescue"}
    ],
    "The Mandalorian Season 3": [
        {"number": 1, "title": "Chapter 17: The Apostate"},
        {"number": 2, "title": "Chapter 18: The Mines of Mandalore"},
        {"number": 3, "title": "Chapter 19: The Convert"},
        {"number": 4, "title": "Chapter 20: The Foundling"},
        {"number": 5, "title": "Chapter 21: The Pirate"},
        {"number": 6, "title": "Chapter 22: Guns for Hire"},
        {"number": 7, "title": "Chapter 23: The Spies"},
        {"number": 8, "title": "Chapter 24: The Return"}
    ]
}

# CARGA INICIAL

def load_initial_episodes():
    if not red.exists(EPISODES_KEY):
        red.set(EPISODES_KEY, json.dumps(episodes_data))
        print("Datos cargados en Redis")

def get_episodes():
    data = red.get(EPISODES_KEY)
    return json.loads(data) if data else {}

load_initial_episodes()

# HELPERS

def get_episode_status(ep_number):
    if red.exists(f"rental:{ep_number}"):
        return "rented"
    elif red.exists(f"reservation:{ep_number}"):
        return "reserved"
    return "available"

def find_episode(temporada, numero):
    episodios = get_episodes()
    if temporada in episodios:
        for ep in episodios[temporada]:
            if ep["number"] == numero:
                return ep
    return None

# RUTAS

@app.route("/")
@app.route("/episodios")
def lista_episodios():
    episodios = get_episodes()

    # Agregar estado a cada episodio
    for temporada in episodios:
        for ep in episodios[temporada]:
            ep["status"] = get_episode_status(ep["number"])

    return render_template("index.html", episodios=episodios)

# RESERVAR

@app.route("/reservar/<string:temporada_url>/<int:numero>", methods=["GET", "POST"])
def reservar(temporada_url, numero):
    temporada = temporada_url.replace('+', ' ')
    episodio = find_episode(temporada, numero)

    if not episodio:
        return "Episodio no encontrado"

    if request.method == "POST":
        if red.exists(f"rental:{numero}"):
            return "Ya está alquilado"

        if red.exists(f"reservation:{numero}"):
            return "Ya está reservado"

        # Crear reserva con TTL 4 min
        red.setex(f"reservation:{numero}", 240, "reserved")

        return render_template(
            "success.html",
            titulo="Reserva creada",
            mensaje=f"{episodio['title']} por 4 minutos"
        )

    return render_template("reserva.html", episodio=episodio)

# CONFIRMAR PAGO
@app.route("/confirm/<string:temporada_url>/<int:numero>", methods=["GET", "POST"])
def confirmar_pago(temporada_url, numero):
    temporada = temporada_url.replace('+', ' ')
    episodio = find_episode(temporada, numero)

    if not episodio:
        return "Episodio no encontrado"

    if request.method == "POST":
        precio = request.form.get("precio")

        if red.exists(f"rental:{numero}"):
            return "Ya está alquilado"

        if not red.exists(f"reservation:{numero}"):
            return "No está reservado o expiró"

        # Eliminar reserva
        red.delete(f"reservation:{numero}")

        # Crear alquiler con TTL 24h
        red.setex(f"rental:{numero}", 86400, precio or "paid")

        return render_template(
            "success.html",
            titulo="Pago confirmado",
            mensaje=f"{episodio['title']} (24h)"
        )

    return render_template("confirmacion.html", episodio=episodio)

# RUN
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)