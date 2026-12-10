import subprocess, imageio_ffmpeg, os, sys, shutil
FF=imageio_ffmpeg.get_ffmpeg_exe()
WORK='/home/user/.ffwork'
os.makedirs(WORK,exist_ok=True)
tmp=os.path.join(WORK,'tmp.mp4')
fc=("[0:v]zoompan=z='1.0+0.00000386*in':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    ":d=1:s=1920x1080:fps=25,setsar=1,trim=duration=2103.4,setpts=PTS-STARTPTS[bg];"
    "[1:v]setsar=1,trim=duration=2103.4,setpts=PTS-STARTPTS[m];"
    "[bg][m]overlay=300:946,fade=t=in:st=0:d=1.5,"
    "fade=t=out:st=2100.4:d=3.0,format=yuv420p[v]")
# بدون +faststart لتجنب إعادة كتابة الملف
cmd=[FF,'-y','-loop','1','-framerate','25','-i','assets/vid/bg.png',
     '-i','/home/user/.ffwork/meter_patch.mp4','-i','audio/كتاب-كيف-تصبح-غنيا-صوتي.mp3',
     '-filter_complex',fc,'-map','[v]','-map','2:a',
     '-c:v','libx264','-preset','veryfast','-crf','24','-maxrate','1800k','-bufsize','3600k',
     '-pix_fmt','yuv420p','-profile:v','high','-level','4.1','-r','25','-g','50',
     '-c:a','aac','-b:a','128k','-ar','44100','-ac','2',
     '-t','2103.4',tmp]
r=subprocess.run(cmd,capture_output=True,text=True)
print('rc',r.returncode, flush=True)
if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
print('tmp ok', round(os.path.getsize(tmp)/1048576,1),'MB', flush=True)
# إعادة الترتيب في الملف النهائي (faststart) — أسرع بكثير لأنه remux
out='videos/كيف-تصبح-غنيا-كتاب-مسموع.mp4'
r2=subprocess.run([FF,'-y','-i',tmp,'-c','copy','-movflags','+faststart',out],
                  capture_output=True,text=True)
print('remux rc',r2.returncode, flush=True)
if r2.returncode: print(r2.stderr[-800:]); sys.exit(1)
print('FINAL', round(os.path.getsize(out)/1048576,1),'MB', flush=True)
os.remove(tmp)
