from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Article, Video
from itertools import chain
from .services.gemini import analyze_soil
from django.http import JsonResponse
import csv
from pathlib import Path
from django.conf import settings
from .notebooks.linear_regression import predict_price

# Create your views here.
def index(request):
    return render(request, 'core/pages/index.html')

def articles_videos(request):
    articles = Article.objects.all().order_by('-date')
    videos = Video.objects.all().order_by('-date')

    for article in articles:
        article.content_type = 'article'

    for video in videos:
        video.content_type = 'video'
    
    content = sorted( chain(articles, videos), key=lambda item: item.date, reverse=True )

    return render(request, 'core/pages/articles_videos.html', {'articles': articles, 'videos': videos, 'content': content})

def qa(request):
    return render(request, 'core/pages/qa.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('/')
        else:
            return render(request, 'core/pages/login.html', {
                'error': "მომხმარებელი ან პაროლი არასწორია"
            })
    return render(request, 'core/pages/login.html')

def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm_password')
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            return render(request, 'core/pages/signup.html', {
                'error': 'ასეთი მეილი უკვე არსებობს!'
            })


        if password != confirm:
            return render(request, 'core/pages/signup.html', {
                'error': "პაროლები არ ემთხვევა ერთმანეთს"
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'core/pages/signup.html', {
                'error': "სახელი უკვე დაკავებულია"
            })

        user = User.objects.create_user(username=username, email=email, password=password)
        return redirect('/')
    return render(request, 'core/pages/signup.html')

def logout_view(request):
    logout(request)
    return redirect('/')

def question(request):
    return render(request, 'core/pages/question.html')

def cow_calculator(request):
    if request.method == "POST":
        csv_file = Path(settings.BASE_DIR) / "core" / "data" / "cow_data.csv"

        fields = [
            "age",
            "weight",
            "height",
            "breed",
            "lactation",
            "liter_per_day",
            "lactation_state",
            "pregnancy",
            "use_purpose",
            "health",
            "condition",
            "health_history",
            "milk_quality",
            "price"
        ]

        def calculate_cow_price():
            # !!! JUST FOR TEST NO REAL PRICE CALCULATION !!!!!!!!!!!!!
            price = 0.0
            return price

        row = {
             field: request.POST.get(field) or "NULL"
             for field in fields if field != "price"
        }

        ml_data = {
            key: float(value) if value != "NULL" else -1
            for key, value in row.items()
        }

        calculated_price = predict_price(ml_data)

        row["price"] = calculated_price

        with open(csv_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)

            if csv_file.stat().st_size == 0:
                writer.writeheader()

            writer.writerow(row)

        messages.success(request, "ძროხის მონაცემები წარმატებით დაემატა!")

        # Keep the price for the page we redirect to
        request.session["cow_price"] = calculated_price

        return redirect(request.path)

    # pop: show the price once, so a later visit starts with an empty card
    price = request.session.pop("cow_price", None)

    return render(request, 'core/pages/cow_evaluation.html', {"price": price})

def soil_analyzer(request):
    context = {}

    if request.method == 'POST':
        image = request.FILES.get("soil_image")

        if not image:
            context["error"] = "გთხოვთ ატვირთოთ ფოტო"
        elif image.content_type not in ["image/jpeg", "image/webp", "image/png"]:
            context["error"] = "გთხოვთ ატვირთოთ მხოლოდ JPG, PNG ან WEBP ფორმატის ფოტო"
        elif image.size > 10 * 1024 * 1024:
            context["error"] = "ფოტო უნდა იყოს 10MB-ზე ნაკლები"
        else:
            try:
                context["result"] = analyze_soil(image)
            except Exception as exc:
                context["error"] = "შეცდომა ანალიზის პროცესში. გთხოვთ სცადოთ მოგვიანებით."
                # context["error"] = str(exc)

    return render(request, 'core/pages/ai-analyser.html', context)