from apscheduler.schedulers.background import BackgroundScheduler
# from .models import ConfigSettings
# from .views import print_test

# def start():
#     config = ConfigSettings.objects.all().first()
    
    
#     scheduler = BackgroundScheduler()
#     scheduler.add_job(print_test, 'interval', minutes=1)
#     scheduler.start()



import os
from apscheduler.schedulers.background import BackgroundScheduler
from .models import ConfigSettings
from .views import main

scheduler = BackgroundScheduler()

def start():
    if os.environ.get("RUN_MAIN") == "true":
        config = ConfigSettings.objects.first()
        if config and config.script_run:
            if not scheduler.get_jobs():
                scheduler.add_job(
                    main,
                    'interval',
                    minutes=config.run_time,
                    id='scraper_job',
                    name='Scraping Job',
                    replace_existing=True
                )
                scheduler.start()
                print(f"✅ APScheduler started — runs every {config.run_time} minute(s)")
        else:
            print("⚠️ Scheduler NOT started — Config not set or script_run is False")



