from django.urls import path, include
from .views import home, new_news_scrapping

urlpatterns = [
    path('', home, name='home'),
    path('start-scrapping/', new_news_scrapping, name='start-scrapping')
]

