import subprocess, imageio_ffmpeg, os, sys
FF=imageio_ffmpeg.get_ffmpeg_exe()
tmp='/home/user/.ffwork/tmp.mp4'
# خلفية ثابتة + مؤشر متحرك (مثبتان بدقة) + تلاشي
fc=("[0:v]scale=1920:1080,setsar=1,trim=duration=2103.4,setpts=PTS-STARTPTS[bg];"
    "[1:v]setsar=1,trim=duration=2103.4,setpts=PTS-STARTPTS[m];"
    "[bg][m]overlay=300:946,fade=t=in:st=0:d=1.5,"
    "fade=t=out:st=2100.4:d=3.0,format=yuv420p[v]")
cmd=[FF,'-y','-loop','1','-framerate','25','-i','assets/vid/bg.png',
     '-i','/home/user/.ffwork/meter_patch.mp4','-i','audio/كتاب-كيف-تصبح-غنيا-صوتي.mp3',
     '-filter_complex',fc,'-map','[v]','-map','2:a',
     '-c:v','libx264','-preset','veryfast','-crf','23','-maxrate','1500k','-bufsize','3000k',
     '-pix_fmt','yuv420p','-profile:v','high','-level','4.1','-r','25','-g','50',
     '-c:a','aac','-b:a','128k','-ar','44100','-ac','2','-t','2103.4',tmp]
r=subprocess.run(cmd,capture_output=True,text=True)
print('rc',r.returncode,flush=True)
if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
print('tmp',round(os.path.getsize(tmp)/1048576,1),'MB',flush=True)
out='videos/كيف-تصبح-غنيا-كتاب-مسموع.mp4'
r2=subprocess.run([FF,'-y','-i',tmp,'-c','copy','-movflags','+faststart',out],capture_output=True,text=True)
print('remux',r2.returncode,flush=True)
if r2.returncode: print(r2.stderr[-600:]); sys.exit(1)
print('FINAL',round(os.path.getsize(out)/1048576,1),'MB',flush=True)
os.remove(tmp)
