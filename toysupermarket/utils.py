import os
import subprocess
import psutil

def play_sound(sound_file):
    try:
        subprocess.run(["aplay", sound_file])
    except Exception as e:
        print(f"Sound playback not supported on this platform: {sound_file}. Error: {e}")


def kill_dups(target_script=None):
    """
    Kill other running processes of the given script name.
    If target_script is None, uses the current script's filename.
    """
    current_pid = os.getpid()
    if target_script is None:
        target_script = os.path.basename(__file__)
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['pid'] == current_pid:
                continue
            if proc.info['cmdline'] and any(target_script in arg for arg in proc.info['cmdline']):
                proc.kill()
        except Exception:
            pass
