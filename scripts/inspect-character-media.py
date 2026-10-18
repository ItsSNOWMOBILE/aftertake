"""Check a decoded character deliverable's actual clock, geometry and coverage."""
from pathlib import Path
import json
import sys
import av

path=Path(sys.argv[1])
with av.open(str(path))as container:
    video=container.streams.video[0]
    result={'width':video.width,'height':video.height,'fps':float(video.average_rate or 0),
        'frames':0,'hasAudio':bool(container.streams.audio),'regularTimestamps':True}
    previous=None
    for frame in container.decode(video=0):
        timestamp=float(frame.pts*frame.time_base)
        if previous is not None and abs(timestamp-previous-1/24)>0.0011:result['regularTimestamps']=False
        previous=timestamp;result['frames']+=1
result['duration']=result['frames']/result['fps'] if result['fps'] else 0
print(json.dumps(result))
