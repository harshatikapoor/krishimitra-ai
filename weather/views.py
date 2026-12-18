import requests
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from accounts.views import get_profile
from analysis import ai

CODES = {0: "Clear sky", 1: "Mostly clear", 2: "Partly cloudy", 3: "Cloudy", 45: "Fog", 48: "Fog", 51: "Light drizzle",
         53: "Drizzle", 55: "Heavy drizzle", 61: "Light rain", 63: "Rain", 65: "Heavy rain", 80: "Rain showers",
         81: "Rain showers", 82: "Violent showers", 95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with hail"}

def geocode(name):
    r = requests.get("https://geocoding-api.open-meteo.com/v1/search", params={"name": name, "count": 1}, timeout=8)
    res = r.json().get("results")
    return (res[0]["latitude"], res[0]["longitude"], f'{res[0]["name"]}, {res[0].get("admin1", "")}') if res else None

def forecast(lat, lon):
    r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=8, params={
        "latitude": lat, "longitude": lon, "timezone": "auto", "forecast_days": 5,
        "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max"})
    r.raise_for_status()
    return r.json()

@login_required
def weather(request):
    profile = get_profile(request.user)
    ctx, place = {}, request.GET.get("place", "").strip()
    lat, lon = request.GET.get("lat"), request.GET.get("lon")
    try:
        if lat and lon:
            lat, lon, label = float(lat), float(lon), "Your device location"
        else:
            found = geocode(place or profile.village or profile.district or profile.state)
            if not found:
                ctx["error"] = "We could not find that place. Type a nearby town or district."
                return render(request, "weather/weather.html", ctx)
            lat, lon, label = found
        data = forecast(lat, lon)
    except (requests.RequestException, ValueError, KeyError):
        ctx["error"] = "Weather service is not reachable right now. Check your internet and try again."
        return render(request, "weather/weather.html", ctx)
    cur, d = data["current"], data["daily"]
    days = [{"date": d["time"][i], "text": CODES.get(d["weather_code"][i], "—"), "max": d["temperature_2m_max"][i],
             "min": d["temperature_2m_min"][i], "rain": d["precipitation_sum"][i],
             "prob": d["precipitation_probability_max"][i]} for i in range(len(d["time"]))]
    # Simple rule-based alerts (computed from forecast numbers, not AI)
    alerts = []
    if any((x["prob"] or 0) >= 70 or (x["rain"] or 0) >= 20 for x in days):
        alerts.append("Heavy or likely rain in the next 5 days. Check field drainage and delay irrigation.")
    if any((x["max"] or 0) >= 40 for x in days):
        alerts.append("Very hot days ahead. Plan irrigation for early morning or evening.")
    if all((x["rain"] or 0) < 1 for x in days):
        alerts.append("Little or no rain expected. Check soil moisture before your next irrigation.")
    ctx.update(label=label, cur=cur, cur_text=CODES.get(cur["weather_code"], "—"), days=days, alerts=alerts, place=place)
    if request.GET.get("advice"):
        summary = f'now {cur["temperature_2m"]}C, humidity {cur["relative_humidity_2m"]}%; ' + "; ".join(
            f'{x["date"]}: {x["min"]}-{x["max"]}C, rain {x["rain"]}mm' for x in days)
        try:
            ctx["advice"] = ai.weather_advice(summary, profile).splitlines()
        except ai.AIError as e:
            ctx["advice_error"] = str(e)
    return render(request, "weather/weather.html", ctx)
