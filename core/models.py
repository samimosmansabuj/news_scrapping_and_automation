from django.db import models

class ScrappingNews(models.Model):
    title = models.CharField(max_length=500, blank=True, null=True)
    url = models.URLField(max_length=500, blank=True, null=True)
    category = models.CharField(max_length=10, blank=True, null=True)
    published_date = models.DateTimeField(blank=True, null=True)
    create_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} - {self.published_date}"


class ConfigSettings(models.Model):
    script_run = models.BooleanField(default=False)
    run_time = models.IntegerField(default=30)
    scraping_section = models.IntegerField(default=2)
    post_create_no = models.IntegerField(default=1)
    
    def __str__(self):
        return f"Default Scrapping Config Settings"
    

