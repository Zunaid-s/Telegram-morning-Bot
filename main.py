from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext, ConversationHandler
import datetime
import requests
import logging

TELEGRAM_BOT_TOKEN = "7787736851:AAHx3c1bG0U_xibmtOasaVdJQjIhOUyrkcw"
WEATHER_API_KEY = "ddc55f13349c42408c692915251101"
NEWS_API_KEY = "a40f200e2e54478284a2aacc19616e0a"

CITY, COUNTRY, TIME = range(3)
user_preferences = {}

logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)

def get_weather_and_aqi(city):
    weather_url = f"http://api.weatherapi.com/v1/forecast.json?key={WEATHER_API_KEY}&q={city}&aqi=yes"

    weather_data = requests.get(weather_url).json()

    if "error" in weather_data:
        return None, None

    weather_report = (
                f"Weather in {city}:\n"
                f"- Temperature: {weather_data['current']['temp_c']}°C\n"
                f"- Weather: {weather_data['current']['condition']['text']}\n"
                f"- Humidity: {weather_data['current']['humidity']}%\n"
                f"- Wind Speed: {weather_data['current']['wind_kph']} kph"
            )

    aqi = weather_data['current']['air_quality']['us-epa-index']
    aqi_levels = ["Good", "Moderate", "Unhealthy for sensitive groups", "Unhealthy", "Very Unhealthy", "Hazardous"]
    aqi_report = f"Air Quality Index (AQI): {aqi} ({aqi_levels[aqi - 1]})"

    return weather_report, aqi_report
    
def get_top_news(NEWS_API_KEY):
    domains = "timesofindia.indiatimes.com, ndtv.com, hindustantimes.com, indianexpress.com, thehindu.com, indiatoday.in, news18.com, firstpost.com, telegraphindia.com, deccanchronicle.com, dnaindia.com, business-standard.com, financialexpress.com, livemint.com, economictimes.indiatimes.com, scroll.in, thequint.com, newsnationtv.com, zeenews.india.com, indiatvnews.com, republicworld.com, dailyo.in, catchnews.com, outlookindia.com, thestatesman.com, theweek.in, mid-day.com, greaterkashmir.com, oneindia.com, sify.com/news, newindianexpress.com, tribuneindia.com, news24online.com, thelogicalindian.com, india.com, indiatimes.com, asianage.com, dailyexcelsior.com, rediff.com/news, freepressjournal.in, indiawest.com, swarajyamag.com, opindia.com, theprint.in, newstodaynet.com, dailypioneer.com, deccanherald.com, bangaloremirror.indiatimes.com, mumbaimirror.indiatimes.com, punjabkesari.in, navbharattimes.indiatimes.com, amarujala.com, dainikbhaskar.com, hindi.news18.com, abplive.com, hindi.india.com, jagran.com, prabhatkhabar.com, patrika.com, aajtak.intoday.in, samachar.com, bbchindi.com, livehindustan.com, prabhasakshi.com, thehansindia.com, businesstoday.in, moneycontrol.com, indiainfoline.com, news18.com/india"

    news_url = f"https://newsapi.org/v2/everything?domains={domains}&pageSize=20&language=en&apiKey={NEWS_API_KEY}"
    try:
        news_data = requests.get(news_url)
        news_data.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return []

    if news_data.status_code == 200:
        articles = news_data.json().get("articles", [])
        valid_articles = [
        article for article in articles
        if '[Removed]' not in article.get('title', '') and '[Removed]' not in article.get('source', {}).get('name', '') and '[Removed]' not in article.get('url', '')][:5]

        news_report = "\n\n".join([f"{i + 1}. {article['title']} ({article['source']['name']})\n"f"Author: {article.get('author', 'N/A')}\n"f"Description: {article.get('description', 'No description available')}\n"f"Link: {article['url']}"
        for i, article in enumerate(valid_articles)])
        return f"Top 5 News:\n\n{news_report}"
    else:
        print(f"Error: {news_data.status_code}, {news_data.text}")
        return []

# Start command handler
async def start(update: Update, context: CallbackContext):
    await update.message.reply_text("Welcome! Please enter your city:")
    return CITY

# City handler
async def city(update: Update, context: CallbackContext):
    chat_id = update.message.chat_id
    user_preferences[chat_id] = {'city': update.message.text}
    await update.message.reply_text("Please enter your country:")
    return COUNTRY

# Country handler
async def country(update: Update, context: CallbackContext):
    chat_id = update.message.chat_id
    user_preferences[chat_id]['country'] = update.message.text
    await update.message.reply_text("Please enter the time you want to receive daily updates (HH:MM, 24-hour format, In UTC Format):")
    #await update.message.reply_text("Please enter the type of news you want (e.g., technology, sports, business):")
    return TIME
        
# Time handler
async def time(update: Update, context: CallbackContext):
    chat_id = update.message.chat_id
    user_time = update.message.text
    try:
        hour, minute = map(int, user_time.split(':'))
        user_preferences[chat_id]['time'] = datetime.time(hour=hour, minute=minute)
    except ValueError:
        await update.message.reply_text("Invalid time format. Please enter the time in HH:MM format.")
        return TIME

    job_queue = context.job_queue
    time = user_preferences[chat_id]['time']
    job_queue.run_daily(send_daily_report, time, chat_id=chat_id)

    await update.message.reply_text(f"You will receive daily updates at {user_time}!")
    return ConversationHandler.END

        # Send daily report
async def send_daily_report(context: CallbackContext):
    chat_id = context.job.chat_id
    user_data = user_preferences.get(chat_id, {})
    city = user_data.get('city')
    country = user_data.get('country')
    news_type = user_data.get('news_type')
    weather_report, aqi_report = get_weather_and_aqi(city)
    news_report = get_top_news(NEWS_API_KEY)

    weather_and_aqi = f"{weather_report}\n\n{aqi_report}"
    news = f"{news_report}\n\n"
    #response3 = f"{news_report}"
    max_message_length = 4096  

    for response in [weather_and_aqi, news]:
        for i in range(0, len(response), max_message_length):
            await context.bot.send_message(chat_id=chat_id, text=response[i:i +max_message_length])

# Stop command handler
async def stop(update: Update, context: CallbackContext):
    chat_id = update.message.chat_id
    user_preferences.pop(chat_id, None)
    await update.message.reply_text("You will no longer receive daily updates.")
    return ConversationHandler.END

def main():
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    job_queue = application.job_queue

    conv_handler = ConversationHandler(
    entry_points=[CommandHandler('start', start)],states={
                    CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, city)],
                    COUNTRY: [MessageHandler(filters.TEXT & ~filters.COMMAND, country)],
                    #NEWS_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, news_type)],
                    TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, time)],
                },
                fallbacks=[CommandHandler('stop', stop)],
            )

    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("stop", stop))

    print("Bot is running...")
    application.run_polling()

if __name__ == "__main__":
    main()