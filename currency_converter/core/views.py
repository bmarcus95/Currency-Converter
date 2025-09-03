# core/views.py

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
import requests
from django.http import JsonResponse

def get_currencies(request):
    url = "https://v6.exchangerate-api.com/v6/f9967fa3845cfc27e4a6a513/latest/USD"
    
    try:
        response = requests.get(url)
        data = response.json()

        if response.status_code == 200 and "conversion_rates" in data:
            currencies = list(data["conversion_rates"].keys())
            return JsonResponse({"currencies": currencies})
        else:
            return JsonResponse({"error": "Failed to fetch currencies"}, status=500)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

def home(request):
    return render(request, 'core/home.html')

def register_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        User.objects.create_user(username=username, password=password)
        return redirect('login')
    return render(request, 'core/register.html')

def login_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
    return render(request, 'core/login.html')

def logout_user(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    result = None
    currencies = {}

    # Fetch currency list from API
    try:
        api_key = settings.EXCHANGE_RATE_API_KEY
        response = requests.get(f'https://v6.exchangerate-api.com/v6/{api_key}/latest/USD')
        data = response.json()
        currencies = data.get('conversion_rates', {})
    except:
        currencies = {}

    if request.method == 'POST':
        from_currency = request.POST['from_currency']
        to_currency = request.POST['to_currency']
        amount = float(request.POST['amount'])

        # Convert using API
        try:
            response = requests.get(f'https://v6.exchangerate-api.com/v6/{api_key}/latest/{from_currency}')
            data = response.json()
            rate = data['conversion_rates'].get(to_currency)
            if rate:
                result = round(rate * amount, 2)
        except:
            result = None

    return render(request, 'core/dashboard.html', {
        'currencies': currencies.keys(),
        'result': result
    })

