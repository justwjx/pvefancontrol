#!/usr/bin/env python3
"""
PVE Fan Controller for ASRock X570 Taichi
Version: 1.0.0 (Production)
Author: System Architect
"""
import os
import time
import signal
import sys
import glob

# === Configuration ===
TARGET_CHIP_NAME = 'nct6775' 
THERMAL_ZONE_PATH = '/sys/class/thermal/thermal_zone0/temp'
PWM_CHANNEL = 'pwm1' 
MIN_TEMP = 45000  # 45°C
MAX_TEMP = 75000  # 75°C
MIN_PWM = 75      # ~30% (Hardware Dependent)
MAX_PWM = 255     # 100%

HWMON_ROOT = None

def log(msg, level="INFO"):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [{level}] {msg}")

def find_nct_path():
    base = '/sys/class/hwmon'
    for path in glob.glob(os.path.join(base, 'hwmon*')):
        try:
            with open(os.path.join(path, 'name'), 'r') as f:
                name = f.read().strip()
                if TARGET_CHIP_NAME in name:
                    return path
        except:
            continue
    return None

def write_pwm(value, mode=None):
    if not HWMON_ROOT: return
    try:
        pwm_path = os.path.join(HWMON_ROOT, PWM_CHANNEL)
        enable_path = os.path.join(HWMON_ROOT, f"{PWM_CHANNEL}_enable")
        
        if mode is not None and os.path.exists(enable_path):
            with open(enable_path, 'w') as f:
                f.write(str(mode))

        with open(pwm_path, 'w') as f:
            f.write(str(int(value)))
    except OSError as e:
        log(f"I/O Error: {e}", "ERROR")
        raise e

def get_cpu_temp():
    try:
        with open(THERMAL_ZONE_PATH, 'r') as f:
            return int(f.read().strip())
    except Exception as e:
        log(f"Read Error: {e}", "CRITICAL")
        raise e

def sanity_check_temp():
    temp = get_cpu_temp()
    log(f"Startup Check: Thermal Zone reads {temp/1000:.1f}°C")
    if temp < 15000 or temp > 95000:
        log("WARNING: Implausible temp reading!", "WARN")

def activate_failsafe(reason="Unknown"):
    log(f"FAILSAFE TRIGGERED: {reason}", "CRITICAL")
    try:
        write_pwm(255, mode=1)
    except:
        pass
    sys.exit(1)

def signal_handler(signum, frame):
    activate_failsafe(f"Signal {signum}")

signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

def main():
    global HWMON_ROOT
    log("Starting PVE Fan Controller v1.0.0...")
    
    HWMON_ROOT = find_nct_path()
    if not HWMON_ROOT:
        log(f"Chip {TARGET_CHIP_NAME} not found!", "FATAL")
        sys.exit(1)
    
    sanity_check_temp()
    write_pwm(255, mode=1)
    time.sleep(2)
    
    while True:
        try:
            temp = get_cpu_temp()
            if temp <= 0 or temp > 110000: raise ValueError(f"Bad Temp: {temp}")

            if temp <= MIN_TEMP: target = MIN_PWM
            elif temp >= MAX_TEMP: target = MAX_PWM
            else:
                ratio = (temp - MIN_TEMP) / (MAX_TEMP - MIN_TEMP)
                target = MIN_PWM + (ratio * (MAX_PWM - MIN_PWM))
            
            write_pwm(target, mode=1)
            time.sleep(3)
        except Exception as e:
            activate_failsafe(str(e))

if __name__ == "__main__":
    main()
