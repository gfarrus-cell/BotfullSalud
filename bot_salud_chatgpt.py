
import logging
import datetime
import matplotlib.pyplot as plt
import io
import random
import os
import openai
from openai import OpenAI
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# TOKEN DIRECTO DE TELEGRAM (copiar el tuyo acá)
TELEGRAM_TOKEN = "8356731546:AAE2hdD4puteeTjwuJCDkQ1TqP0LfBOl5wM"

# API Key de OpenAI
openai_api_key = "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"
client = OpenAI(api_key=openai_api_key)

plan_alimentacion = {
    "Desayuno": "Omelette de claras + avena",
    "Almuerzo": "Pechuga de pollo + ensalada cocida",
    "Merienda": "Yogur proteico + frutos secos",
    "Cena": "Pescado al horno + verduras al vapor"
}

plan_ejercicios = {
    "Lunes": "Cardio 30 min + Pesas 45 min",
    "Martes": "Descanso o yoga ligero",
    "Miércoles": "Cardio 30 min + Pesas 45 min",
    "Jueves": "Caminata 45 min",
    "Viernes": "Cardio 30 min + Pesas 45 min",
    "Sábado": "Actividad recreativa (bicicleta, nadar)",
    "Domingo": "Descanso"
}

pesos = {}
frases_motivacionales = [
    "¡Excelente trabajo! Cada paso cuenta 💪",
    "No te rindas, estás más cerca de tu meta 🚀",
    "Hoy es un gran día para mejorar tu salud 🥗",
    "¡Sigue así! La constancia es la clave 🔑",
    "Pequeños cambios hacen grandes resultados 🌟"
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot de salud con IA listo. Usa /plan, /ejercicios, /peso, /grafico o háblame directo.")

async def mostrar_plan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = "\n".join([f"{k}: {v}" for k,v in plan_alimentacion.items()])
    await update.message.reply_text(f"🍎 Tu plan de alimentación:\n{texto}")

async def mostrar_ejercicios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = "\n".join([f"{k}: {v}" for k,v in plan_ejercicios.items()])
    await update.message.reply_text(f"💪 Plan de ejercicios:\n{texto}")

async def registrar_peso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        peso = float(context.args[0])
        fecha = datetime.date.today().strftime('%d-%m')
        user_id = update.effective_user.id
        if user_id not in pesos:
            pesos[user_id] = []
        pesos[user_id].append((fecha, peso))
        await update.message.reply_text(f"✅ Peso registrado: {peso} kg ({fecha})")
        await update.message.reply_text(random.choice(frases_motivacionales))
    except Exception:
        await update.message.reply_text("⚠️ Usa el formato: /peso 85.5")

async def grafico_peso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in pesos or len(pesos[user_id]) < 2:
        await update.message.reply_text("Necesitas al menos 2 registros para ver el gráfico.")
        return
    fechas, valores = zip(*pesos[user_id])
    plt.figure()
    plt.plot(fechas, valores, marker='o')
    plt.title('Progreso de Peso')
    plt.xlabel('Fecha')
    plt.ylabel('Peso (kg)')
    plt.grid(True)
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    await update.message.reply_photo(photo=buf)

async def recordatorio(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    hoy = datetime.date.today().strftime('%A')
    dias_map = {
        "Monday": "Lunes",
        "Tuesday": "Martes",
        "Wednesday": "Miércoles",
        "Thursday": "Jueves",
        "Friday": "Viernes",
        "Saturday": "Sábado",
        "Sunday": "Domingo"
    }
    dia_actual = dias_map.get(hoy, "Lunes")
    ejercicio_hoy = plan_ejercicios.get(dia_actual, "Descanso")
    mensaje = f"📅 Hoy es {dia_actual}.\n🍎 Alimentación: Usa /plan.\n💪 Ejercicio recomendado: {ejercicio_hoy}\n{random.choice(frases_motivacionales)}"
    await context.bot.send_message(job.chat_id, text=mensaje)

async def set_recordatorio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    context.job_queue.run_daily(recordatorio, time=datetime.time(hour=9, minute=0), chat_id=chat_id)
    context.job_queue.run_daily(recordatorio, time=datetime.time(hour=13, minute=0), chat_id=chat_id)
    context.job_queue.run_daily(recordatorio, time=datetime.time(hour=20, minute=0), chat_id=chat_id)
    await update.message.reply_text("✅ Recordatorios activados con alimentación y ejercicio dinámico.")

async def chat_ia(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    try:
        # Llamada a OpenAI usando el cliente probado
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un coach de salud y fitness motivador."},
                {"role": "user", "content": user_message}
            ]
        )
        answer = response.choices[0].message.content
        await update.message.reply_text(answer)
    except Exception as e:
        await update.message.reply_text("❌ Error con la IA. Verifica tu API Key.")
        print("Error OpenAI:", e)


app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("plan", mostrar_plan))
app.add_handler(CommandHandler("ejercicios", mostrar_ejercicios))
app.add_handler(CommandHandler("peso", registrar_peso))
app.add_handler(CommandHandler("grafico", grafico_peso))
app.add_handler(CommandHandler("recordatorio", set_recordatorio))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_ia))
app.run_polling()
