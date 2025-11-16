from bs4 import BeautifulSoup
from dotenv import load_dotenv
from requests.auth import HTTPBasicAuth
from datetime import datetime, timedelta
from core.utils import uploadMediaFile
import requests
import os
import pytz
import re
from core.models import ScrappingNews

bd_tz = pytz.timezone("Asia/Dhaka")
load_dotenv()

headers = {"User-Agent": "Mozilla/5.0"}

# ======================================================================================================
# =================================latest News Selected Fanctions Start=================================
# ======================================================================================================

#Function for scrapping single news=======================================================
def single_news_scrapping(news_url):
    news_view_request = requests.get(news_url, headers=headers)
    news_view = BeautifulSoup(news_view_request.content, "html.parser")
    return news_view

#Function for parse news time==============================================================
def parse_news_time(news_time_str):
    # Remove ordinal suffix like '1st', '2nd', '3rd', '4th'
    time = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', news_time_str)
    try:
        news_time = datetime.strptime(time, "%d %B, %Y %I:%M %p")
        return bd_tz.localize(news_time)
    except Exception as e:
        print("Time parsing failed:", e)
        return None

#Function for Check with title this news created or not=====================================
def check_with_title(post_title):
    post_list = []
    params = {
        'after': datetime.now().strftime("%Y-%m-%dT00:00:00"),
        '_fields': 'title,date',
        'per_page': 100,
    }
    response = requests.get("https://www.banglatrend.online/wp-json/wp/v2/posts", params=params)
    if response.status_code == 200:
        posts = response.json()
        for post in posts[:15]:
            post_list.append(post['title']['rendered'])
    else:
        print("❌ Failed to fetch posts:", response.status_code)
    
    if post_title in post_list:
        return False
    return True


#Funcation for verify latest news=============================================================
def verify_latest_news(latest_news_list):
    list = []
    for news_url in latest_news_list:
        news_view = single_news_scrapping(news_url)
        news_time = parse_news_time(news_view.find("time").get_text(strip=True))
        news_title = check_with_title(news_view.find("h1", class_="story-title").get_text(strip=True))
        if news_time and (datetime.now(bd_tz) - news_time) <= timedelta(minutes=120) and news_title:
            list.append(news_url)
    return list

#function for Get list of Latest news===========================================================
def scrapping_home_page():
    #Define a list for latest news-------------------------
    latest_news_list = []
    
    #Scrapping Start Home/Site
    site_view_request = requests.get(os.getenv("NEWS_SITE_URL"), headers=headers)
    site_view = BeautifulSoup(site_view_request.content, "html.parser")
    
    #Add Feature latest News in Latest news List-----------
    latest_news_list.append(site_view.find_all("section", id="post")[0].select("article.article")[0].find("a", class_="story-link")["href"])
    
    #Add latest News in Latest news List-------------------
    latest_articles_section = site_view.find_all("section", id="post")[1].select("article.article")
    for article in latest_articles_section:
        latest_news_list.append(article.find("a")["href"])
    
    #cleaning news for post within 5 munites
    latest_news_list = verify_latest_news(latest_news_list)
    if latest_news_list:
        return latest_news_list
    else:
        return None

# ======================================================================================================
# =================================latest News Selected Fanctions Start=================================
# ======================================================================================================

def unmatch_category_selection(category_name):
    category_keyword = {
        'অপরাধ': [],
        'আন্তর্জাতিক': [],
        'খেলাধুলা': ["ক্রিকেট", "ফুটবল", "অলিম্পিক", "খেলোয়ার"],
        'গাইড এবং টিপস': [],
        'চাকরি': [],
        'জাতীয়': [],
        'জীবনযাপন': [],
        'বাণিজ্য': [],
        'বিনোদন': ["শিল্প ও সাহিত্য"],
        'মতামত': [],
        'রাজনীতি': [],
        'সারাদেশ': [],
    }
    for key, values in category_keyword.items():
        if category_name in values:
            return key
    return None

#function for Get news Category===========================================================
def get_matching_category(category_name):
    category_name = category_name.strip()
    try:
        response = requests.get(os.getenv('CLIENT_SITE_CATEGORY_GET_API_ENDPOINT'))
        if response.status_code == 200:
            categories = {cat['name'].strip(): cat['id'] for cat in response.json()}
            category = categories[category_name] if category_name in categories.keys() else None
            if category is not None:
                return category
            else:
                matching_category = unmatch_category_selection(category_name)
                category = categories[matching_category] if matching_category in categories.keys() else None
                if category:
                    return category
                return None
        else:
            return None
    except Exception as e:
        return None


import torch
from transformers import pipeline
import sentencepiece

#function for Scrapping news and Create post===========================================================
def create_post(news_url, count):
    news_view = single_news_scrapping(news_url)
    
    paraphraser = pipeline("text2text-generation", model="Vamsi/T5_Paraphrase_Paws")
    
    title = news_view.find("h1", class_="story-title").get_text(strip=True)
    paraphraser_title = paraphraser(title, max_length=256)[0]['generated_text']
    print('-----------------', paraphraser_title)
    category = get_matching_category(news_view.find("a", class_="story-tag-link").get_text(strip=True))
    feature_image_url = news_view.find("img", class_="wp-post-image")['src']
    article_text_content = []
    for p in news_view.find("div", class_="article-content").find_all("p"):
        if not p.find("img") and len(p.text) > 10:
            article_text_content.append(p.get_text(strip=True))
    article_text_content.append("সোর্স যমুনা নিউজ।")
    
    ScrappingNews.objects.create(
        title = title,
        url = news_url,
        category = category,
        published_date = parse_news_time(news_view.find("time").get_text(strip=True))
        # published_date = news_view.find("time").get_text(strip=True)
    )
    
    #Create Post=============================================================================
    # create_post_api_url = os.getenv("CLIENT_SITE_CREATE_POST_API_ENDPOINT")
    # username = os.getenv("CLIENT_USERNAME")
    # password = os.getenv("CLIENT_APP_PASSWORD")
    # feature_image = uploadMediaFile(feature_image_url, title)

    # post_data = {
    #     "title": f"{title}",
    #     "content": "<p>" + "<br><br>".join(article_text_content) + "<p>",
    #     # "content": f"{article_text_content}",
    #     "status": "publish",
    #     "featured_media": feature_image,
    #     "categories": category
    # }
    # response = requests.post(
    #     url=create_post_api_url,
    #     auth=HTTPBasicAuth(username, password),
    #     json=post_data
    # )
    # return response.json().get("link")




