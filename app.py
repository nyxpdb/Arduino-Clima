from flask import Flask, render_template, request
import RPi.GPIO as GPIO
import requests

app = Flask(__name__)

# --- ConfiguraÃ§Ã£o GPIO ---
GPIO.setmode(GPIO.BOARD)
GPIO.setwarnings(False)

LED_VERMELHO = 40
LED_AMARELO = 38
LED_VERDE = 36
LEDS = [LED_VERMELHO, LED_AMARELO, LED_VERDE]

for led in LEDS:
    GPIO.setup(led, GPIO.OUT)
    GPIO.output(led, GPIO.LOW)

estado_led = "Desligado"
dados_clima = {}

# --- API OpenWeatherMap ---
API_KEY = "" //api key here

# --- FunÃ§Ãµes ---
def atualizar_led(condicao):
    global estado_led
    GPIO.output(LEDS, GPIO.LOW)
    c = condicao.lower()

    if "rain" in c or "drizzle" in c or "storm" in c:
        GPIO.output(LED_VERMELHO, GPIO.HIGH)
        estado_led = "Vermelho"
    elif "clear" in c:
        GPIO.output(LED_VERDE, GPIO.HIGH)
        estado_led = "Verde"
    elif "cloud" in c:
        GPIO.output(LED_AMARELO, GPIO.HIGH)
        estado_led = "Amarelo"
    else:
        GPIO.output(LED_AMARELO, GPIO.HIGH)
        estado_led = "Amarelo"


def buscar_clima(cidade):
    global dados_clima
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={cidade}&appid={API_KEY}&units=metric&lang=pt_br"
        resposta = requests.get(url, timeout=5)

        if resposta.status_code != 200:
            dados_clima = {"erro": "Cidade nÃ£o encontrada ou erro na API."}
            GPIO.output(LEDS, GPIO.LOW)
            return

        dados = resposta.json()
        condicao = dados["weather"][0]["main"]
        atualizar_led(condicao)

        dados_clima = {
            "cidade": dados["name"],
            "pais": dados["sys"]["country"],
            "temp": round(dados["main"]["temp"]),
            "descricao": dados["weather"][0]["description"],
            "icone": dados["weather"][0]["icon"],
            "condicao": condicao
        }

    except Exception as e:
        dados_clima = {"erro": f"Erro ao obter clima: {e}"}
        GPIO.output(LEDS, GPIO.LOW)


# --- Rotas ---
@app.route('/')
def index():
    cidade = request.args.get("cidade", "SÃ£o Paulo")
    buscar_clima(cidade)
    return render_template("index.html", clima=dados_clima, estado=estado_led)


@app.route('/resetar')
def resetar():
    global estado_led
    GPIO.output(LEDS, GPIO.LOW)
    estado_led = "Desligado"
    return render_template("index.html", clima=dados_clima, estado=estado_led)


# --- Main ---
if __name__ == "__main__":
    try:
        app.run(host="0.0.0.0", port=5000)
    finally:
        GPIO.cleanup()

