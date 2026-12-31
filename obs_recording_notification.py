import tkinter as tk
from tkinter import *
import threading
import time
import obspython as obs

# --------------------------------------------------

window = None
app_instance = None

# Global Script Settings Defaults
enable_vertical = True
show_vertical_prefix = True
custom_output_names = ""
display_duration = 3

last_notification = {"key": None, "time": 0}
last_active_states = {}
tracked_outputs = set()

KNOWN_OUTPUT_NAMES = [
    # Aitum Vertical & Backtrack output names
    "Backtrack",
    "backtrack",
    "Backtrack Recording",
    "backtrack_recording",
    "Vertical Backtrack",
    "vertical_backtrack",
    "Vertical Record",
    "vertical_record",
    "Vertical Recording",
    "vertical_recording",
    "Vertical Stream",
    "vertical_stream",
    "Vertical Streaming",
    "vertical_streaming",
    "Aitum Vertical Record",
    "Aitum Vertical Backtrack",
    "Aitum Vertical Stream",
    "Aitum Vertical",
    "vertical_canvas",
    "vertical_output",
    # Standard OBS outputs
    "adv_file_output",
    "simple_file_output",
    "ffmpeg_output",
    "replay_buffer",
    "Replay Buffer",
]

class Application(tk.Frame):              
    def __init__(self, master=None):
        tk.Frame.__init__(self, master)
        self.config(bg="#1a1a1a")   
        self.pack()                
        
        # Position at top-right of screen (Width 250 to comfortably fit longer titles)
        screen_width = self.master.winfo_screenwidth()
        self.master.geometry(f'250x50+{screen_width-260}+20')
        
        self.master.attributes('-alpha', 0.0) # Start hidden
        self.master.configure(bg='#0f0f0f') # Darker background
        self.master.overrideredirect(1) # Borderless window
        self.master.attributes('-topmost', True) # Always on top

        # Add rounded corners effect
        self.master.attributes('-transparentcolor', '#0f0f0f')
        self.config(bg='#0f0f0f')

        self.is_animating = False
        self.last_state = None

        # Modern container frame with subtle border
        container = Frame(self, bg='#252525', bd=0, highlightthickness=1, 
                         highlightbackground='#404040', highlightcolor='#404040')
        container.pack(padx=5, pady=5, fill=BOTH, expand=True)

        global canvas
        canvas = Canvas(container, height=30, width=30, bg='#252525', highlightthickness=0)
        # Default REC indicator
        canvas.create_oval(25, 25, 5, 5, outline='#000000', fill='#000000')
        canvas.create_oval(24, 24, 6, 6, outline='#404040', fill='#252525')
        canvas.create_oval(22, 22, 8, 8, fill='#ff3333')
        canvas.grid(row=0, column=0, padx=(10,5), pady=5)

        global label
        label = Label(container, text="Recording Started", font=('Segoe UI', 10, 'bold'))
        label.grid(row=0, column=1, padx=(0,15), pady=5)
        label.config(bg="#252525", fg="#ffffff")

    def show_notification(self, ntype, nstate):
        self.notification_type = ntype
        self.notification_state = nstate
        
        use_prefix = show_vertical_prefix if 'show_vertical_prefix' in globals() else True

        if ntype == 'recording':
            if nstate == 'started':
                txt = "Recording Started"
                icon_color = '#ff3333'
                icon_type = 'circle'
            elif nstate == 'stopped':
                txt = "Recording Stopped"
                icon_type = 'checkmark'
            else:
                txt = "Recording Saved"
                icon_type = 'checkmark'
        elif ntype == 'vertical_recording':
            if nstate == 'started':
                txt = "Vertical Recording Started" if use_prefix else "Recording Started"
                icon_color = '#ff3366'
                icon_type = 'circle'
            elif nstate == 'stopped':
                txt = "Vertical Recording Stopped" if use_prefix else "Recording Stopped"
                icon_type = 'checkmark'
            else:
                txt = "Vertical Recording Saved" if use_prefix else "Recording Saved"
                icon_type = 'checkmark'
        elif ntype == 'replay':
            if nstate == 'started':
                txt = "Replay Buffer Started"
                icon_color = '#0099ff'
                icon_type = 'circle'
            elif nstate == 'stopped':
                txt = "Replay Buffer Stopped"
                icon_type = 'checkmark'
            else:
                txt = "Replay Buffer Saved"
                icon_color = '#0099ff'
                icon_type = 'circle'
        elif ntype == 'vertical_replay':
            if nstate == 'started':
                txt = "Vertical Backtrack Started" if use_prefix else "Backtrack Started"
                icon_color = '#00e5ff'
                icon_type = 'circle'
            elif nstate == 'stopped':
                txt = "Vertical Backtrack Stopped" if use_prefix else "Backtrack Stopped"
                icon_type = 'checkmark'
            else:
                txt = "Vertical Backtrack Saved" if use_prefix else "Backtrack Saved"
                icon_color = '#00e5ff'
                icon_type = 'circle'
        elif ntype == 'vertical_stream':
            if nstate == 'started':
                txt = "Vertical Stream Started" if use_prefix else "Stream Started"
                icon_color = '#a000ff'
                icon_type = 'circle'
            else:
                txt = "Vertical Stream Stopped" if use_prefix else "Stream Stopped"
                icon_type = 'checkmark'
        else:
            txt = f"{ntype.title()} {nstate.title()}"
            icon_color = '#ff3333'
            icon_type = 'circle'

        label.config(text=txt)
        canvas.delete("all")
        
        canvas.create_oval(25, 25, 5, 5, outline='#000000', fill='#000000')
        canvas.create_oval(24, 24, 6, 6, outline='#404040', fill='#252525')

        if icon_type == 'checkmark':
            canvas.create_line(10, 15, 15, 20, fill='#00cc00', width=3)
            canvas.create_line(15, 20, 22, 10, fill='#00cc00', width=3)
        else:
            canvas.create_oval(22, 22, 8, 8, fill=icon_color)

        self.master.attributes('-alpha', 0.0)
        self.fade_in()

    def fade_in(self):
        try:
            current = float(self.master.attributes('-alpha'))
            if current < 0.9:
                current += 0.1
                self.master.attributes('-alpha', current)
                self.after(30, self.fade_in)
            else:
                duration_ms = int(display_duration * 1000) if 'display_duration' in globals() else 3000
                self.after(duration_ms, self.fade_out)
        except Exception:
            pass

    def fade_out(self):
        try:
            current = float(self.master.attributes('-alpha'))
            if current > 0.1:
                current -= 0.1
                self.master.attributes('-alpha', current)
                self.after(30, self.fade_out)
            else:
                self.master.attributes('-alpha', 0.0)
                if hasattr(self, 'notification_type'):
                    delattr(self, 'notification_type')
                if hasattr(self, 'notification_state'):
                    delattr(self, 'notification_state')
        except Exception:
            pass

    def check_loop_status(self):
        self.after(500, self.check_loop_status)
    
 
def runtk():  # runs in background thread
    global app_instance
    app_instance = Application()                        
    app_instance.master.title('OBS Recording Notification')  
    app_instance.check_loop_status()
    app_instance.mainloop()
    app_instance = None  # Clear reference when window closes
        
    
thd = threading.Thread(target=runtk)   # gui thread
thd.daemon = True  # background thread will exit if main thread exits


# ----------------------------   OBS script & Output Handlers ------------------------------------------------------------

def trigger_notification(ntype, nstate):
    global last_notification, app_instance
    now = time.time()
    key = f"{ntype}_{nstate}"
    # Debounce duplicate events triggered within 1.5 seconds
    if last_notification["key"] == key and (now - last_notification["time"]) < 1.5:
        return
    last_notification["key"] = key
    last_notification["time"] = now

    if app_instance and hasattr(app_instance, 'master') and app_instance.master.winfo_exists():
        app_instance.after(0, lambda: app_instance.show_notification(ntype, nstate))


def classify_output(name, output_id):
    full_str = (str(name) + " " + str(output_id)).lower()
    is_backtrack = ("backtrack" in full_str)
    is_replay = ("replay" in full_str)
    is_vertical = ("vertical" in full_str) or ("aitum" in full_str) or is_backtrack
    is_stream = ("stream" in full_str) and ("record" not in full_str)

    if is_backtrack:
        return "vertical_replay"
    elif is_vertical:
        if is_replay:
            return "vertical_replay"
        elif is_stream:
            return "vertical_stream"
        else:
            return "vertical_recording"
    else:
        if is_replay:
            return "replay"
        elif is_stream:
            return "stream"
        else:
            return "recording"


def attach_signals_to_output(output, category):
    try:
        out_key = str(output.this) if hasattr(output, 'this') else id(output)
    except Exception:
        out_key = id(output)

    if out_key in tracked_outputs:
        return

    handler = obs.obs_output_get_signal_handler(output)
    if handler:
        cb_start = create_signal_callback(category, "started")
        cb_stop = create_signal_callback(category, "stopped")
        cb_save = create_signal_callback(category, "saved")

        obs.signal_handler_connect(handler, "start", cb_start)
        obs.signal_handler_connect(handler, "starting", cb_start)
        obs.signal_handler_connect(handler, "stop", cb_stop)
        obs.signal_handler_connect(handler, "stopping", cb_stop)
        obs.signal_handler_connect(handler, "save", cb_save)
        obs.signal_handler_connect(handler, "saved", cb_save)

        tracked_outputs.add(out_key)


def create_signal_callback(category, state):
    def signal_cb(calldata):
        trigger_notification(category, state)
    return signal_cb


def scan_and_attach_output_signals():
    if not enable_vertical:
        return

    names_to_check = list(KNOWN_OUTPUT_NAMES)
    if custom_output_names:
        for cname in custom_output_names.split(","):
            cname_str = cname.strip()
            if cname_str and cname_str not in names_to_check:
                names_to_check.append(cname_str)

    for name in names_to_check:
        try:
            output = obs.obs_get_output_by_name(name)
            if output:
                output_id = obs.obs_output_get_id(output) or ""
                category = classify_output(name, output_id)
                attach_signals_to_output(output, category)

                # Poll active status as secondary fallback
                active = obs.obs_output_active(output)
                prev_active = last_active_states.get(name)
                if prev_active is not None and prev_active != active:
                    if active:
                        trigger_notification(category, "started")
                    else:
                        trigger_notification(category, "stopped")
                last_active_states[name] = active

                obs.obs_output_release(output)
        except Exception:
            pass


def frontend_event_handler(data):
    if data == obs.OBS_FRONTEND_EVENT_FINISHED_LOADING:
        if not thd.is_alive():
            thd.start()
        return

    if data == obs.OBS_FRONTEND_EVENT_RECORDING_STARTING:
        trigger_notification('recording', 'started')

    elif data == obs.OBS_FRONTEND_EVENT_RECORDING_STOPPED:
        trigger_notification('recording', 'stopped')

    elif data == obs.OBS_FRONTEND_EVENT_REPLAY_BUFFER_STARTING:
        trigger_notification('replay', 'started')

    elif data == obs.OBS_FRONTEND_EVENT_REPLAY_BUFFER_STOPPED:
        trigger_notification('replay', 'stopped')

    elif data == obs.OBS_FRONTEND_EVENT_REPLAY_BUFFER_SAVED:
        trigger_notification('replay', 'saved')


def script_description():
    return ("OBS Shadowplay-style Notification\n\n"
            "Shows a brief notification when recording starts/stops or replay/backtrack saves.\n\n"
            "Supports standard OBS recording/replay buffer AND Aitum Vertical Streaming / Canvas plugin.\n\n"
            "Requires Python 3.6.8 with Tkinter")

def script_defaults(settings):
    obs.obs_data_set_default_bool(settings, "enable_vertical", True)
    obs.obs_data_set_default_bool(settings, "show_vertical_prefix", True)
    obs.obs_data_set_default_string(settings, "custom_output_names", "")
    obs.obs_data_set_default_int(settings, "display_duration", 3)

def script_properties():
    props = obs.obs_properties_create()
    obs.obs_properties_add_bool(props, "enable_vertical", "Enable Aitum Vertical Canvas Notifications")
    obs.obs_properties_add_bool(props, "show_vertical_prefix", "Show 'Vertical' Prefix in Notifications")
    obs.obs_properties_add_text(props, "custom_output_names", "Custom Output Names (comma-separated)", obs.OBS_TEXT_DEFAULT)
    obs.obs_properties_add_int(props, "display_duration", "Display Duration (seconds)", 1, 10, 1)
    return props

def script_update(settings):
    global enable_vertical, show_vertical_prefix, custom_output_names, display_duration
    enable_vertical = obs.obs_data_get_bool(settings, "enable_vertical")
    show_vertical_prefix = obs.obs_data_get_bool(settings, "show_vertical_prefix")
    custom_output_names = obs.obs_data_get_string(settings, "custom_output_names") or ""
    display_duration = obs.obs_data_get_int(settings, "display_duration")

def script_load(settings):
    if not thd.is_alive():
        thd.start()
    obs.timer_add(scan_and_attach_output_signals, 1000)

def script_unload():
    obs.timer_remove(scan_and_attach_output_signals)


obs.obs_frontend_add_event_callback(frontend_event_handler)

