import hid
import subprocess
import time

DEVICE_PATH = b'/dev/hidraw15'

RED = [0,1,0,0,0,0,0,0]
WHITE = [0,255,0,0,0,0,0,0]

device = hid.device()
device.open_path(DEVICE_PATH)

print("MuteMe connected")

last_press = 0
last_state = None


def mic_muted():
    r = subprocess.run(
        ["pactl","get-source-mute","@DEFAULT_SOURCE@"],
        capture_output=True,
        text=True
    )
    return "yes" in r.stdout


def update_led():
    if mic_muted():
        device.write(RED)
    else:
        device.write(WHITE)


# set LED at startup
update_led()

while True:
    data = device.read(8)

    if data and data[3] == 4:
        now = time.time()

        if now - last_press > 0.5:
            subprocess.run([
                "pactl",
                "set-source-mute",
                "@DEFAULT_SOURCE@",
                "toggle"
            ])

            time.sleep(0.1)
            update_led()

            last_press = now
