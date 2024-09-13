
# Benjamin Waters | CSM SALER Research | 5/30/2024


from datetime import datetime

# Global variables to toggle microsecond precision and date inclusion
use_microseconds = True
include_date = False

def init_timestamp(use_microsec, include_dt):
    global use_microseconds, include_date
    use_microseconds = use_microsec
    include_date = include_dt

def timestamped_print(*args, **kwargs):
    now = datetime.utcnow()
    if include_date:
        if use_microseconds:
            timestamp = now.strftime('%Y-%m-%d %H:%M:%S.%f')
        else:
            timestamp = now.strftime('%Y-%m-%d %H:%M:%S')
    else:
        if use_microseconds:
            timestamp = now.strftime('%H:%M:%S.%f')
        else:
            timestamp = now.strftime('%H:%M:%S')
    print(f"{timestamp}:", *args, **kwargs)