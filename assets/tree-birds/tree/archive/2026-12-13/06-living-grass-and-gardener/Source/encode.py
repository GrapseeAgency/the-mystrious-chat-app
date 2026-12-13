"""Encode the raw Workbench frames at their original relative timing, with shot headings."""
from pathlib import Path
import subprocess,sys
source,target=Path(sys.argv[1]),Path(sys.argv[2])
count=len(list(source.glob('*.png')))
assert count==214,count
stages=[(0,23,'The living verge'),(23,46,'Drought and leaf cover'),(46,71,'Clearing the leaves'),(71,87,'Adding compost'),(87,113,'Watering grass and roots'),(113,135,'New shoots'),(135,158,'Left uncut'),(158,199,'Mowing'),(199,214,'After the cut')]
filters=['scale=1040:542:flags=lanczos','setsar=1']
for i,(lo,hi,label) in enumerate(stages,1):
    when=":enable='between(n,%d,%d)'"%(lo,hi-1)
    filters.append("drawtext=font='DejaVu Sans':text='%02d / 09':fontsize=13:fontcolor=0x5B755F:x=32:y=24"%i+when)
    filters.append("drawtext=font='DejaVu Sans Bold':text='"+label+"':fontsize=23:fontcolor=0x163727:x=31:y=46"+when)
filters.extend(['format=yuv420p'])
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-n','-framerate','12','-start_number','0','-i',str(source/'%04d.png'),'-filter_threads','2','-vf',','.join(filters),'-an','-c:v','libx264','-threads','2','-crf','16','-preset','fast','-movflags','+faststart',str(target)],check=True)
