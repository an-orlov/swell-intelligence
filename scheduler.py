import schedule
import time
from fetch import run_fetch_cycle

schedule.every(6).hours.do(run_fetch_cycle)

if __name__ == "__main__":
    run_fetch_cycle()  # immediate run on start
    while True:
        schedule.run_pending()
        time.sleep(60)