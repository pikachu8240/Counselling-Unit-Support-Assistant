Screen-recording the running site (1080p)
1. Start the app:  python app.py   (default http://127.0.0.1:5000; the scripts expect port 5055: edit B = "..." at the top)
2. pip install playwright && playwright install chromium   (the scripts use /usr/bin/google-chrome; change executable_path on your machine)
3. python record_site_tour.py a      -> numbered frames
   python record_student_journey.py b
4. python make_video.py a out.mp4   (needs ffmpeg)
Recording yourself instead: Windows Win+G (Xbox Game Bar) or OBS Studio; Mac Cmd+Shift+5.
The site shows a yellow cursor dot and captions only inside these scripts; the normal site is unchanged.
