import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import os
import sys

logger = logging.getLogger("openclaw.scheduler")

def run_job_search():
    logger.info("CRON TRIGGER: Weekly Job Search started.")
    try:
        from src.engine.sub_agent import SubAgent
        root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        agent = SubAgent("job_search", root_dir)
        result = agent.execute("Lakukan pencarian mingguan untuk lowongan Apoteker Rumah Sakit sesuai profil memory.")
        logger.info(f"Weekly Job Search complete. Result:\n{result}")
    except Exception as e:
        logger.error(f"Failed to execute job_search cron: {e}")

def run_idx_analysis():
    logger.info("CRON TRIGGER: Weekly IDX Market Sweep started.")
    try:
        from src.engine.sub_agent import SubAgent
        root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        agent = SubAgent("idx_stock_analysis", root_dir)
        result = agent.execute("Lakukan analisis mingguan pada emiten kesehatan BEI.")
        logger.info(f"Weekly IDX sweep complete. Result:\n{result}")
    except Exception as e:
        logger.error(f"Failed to execute idx_stock_analysis cron: {e}")

def start_scheduler():
    scheduler = BackgroundScheduler()
    
    # Mondays 8:00 AM (Job Search)
    scheduler.add_job(
        run_job_search, 
        CronTrigger(day_of_week='mon', hour=8, minute=0, timezone='Asia/Jakarta'),
        id="weekly_job_search",
        replace_existing=True
    )
    
    # Wednesdays 9:00 AM (IDX Sweep)
    scheduler.add_job(
        run_idx_analysis, 
        CronTrigger(day_of_week='wed', hour=9, minute=0, timezone='Asia/Jakarta'),
        id="weekly_idx_sweep",
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("Background Scheduler initialized. Crons active (Job Search: Mon 08:00, IDX: Wed 09:00 WIB).")
    return scheduler
