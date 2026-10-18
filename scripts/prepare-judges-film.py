"""Add a narration-first technical walkthrough to the reviewed native film project.

The short review remains unchanged. Capture the actual judges editor reveal
before the final pass, import the resulting project in Film, then export there.
"""
import argparse,copy,hashlib,json,math,uuid
from pathlib import Path
from urllib.parse import urlsplit,quote
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--url',default='http://127.0.0.1:4326');parser.add_argument('--capture-pass',action='store_true');args=parser.parse_args()
url=urlsplit(args.url)
if url.scheme!='http' or url.hostname not in ['localhost','127.0.0.1'] or url.username or url.password or url.path not in ['', '/'] or url.query or url.fragment:parser.error('Choose a loopback studio URL.')
BASE=args.url.rstrip('/');OUT=ROOT/'examples/judges-film';MEDIA=OUT/'media';MEDIA.mkdir(parents=True,exist_ok=True)
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def save(path,value):path.write_bytes((json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def api(route,value=None,name=None):
    headers={'Content-Type':'application/octet-stream' if name else 'application/json'}
    data=value if name else json.dumps(value).encode() if value is not None else None
    if name:route+='?name='+quote(name)
    with urllib.request.urlopen(urllib.request.Request(BASE+route,data=data,headers=headers),timeout=270) as response:return json.load(response)
assets=api('/api/films/assets');files={}
def asset(path):
    path=path.resolve()
    if ROOT not in path.parents:raise ValueError('Keep the film assets inside the source checkout.')
    digest=sha(path);item=next((a for a in assets if a['sha256']==digest),None)
    if not item:item=api('/api/films/assets',path.read_bytes(),path.name);assets.append(item)
    files[item['id']]={'path':path.relative_to(ROOT).as_posix(),'sha256':digest};return item
base=read(ROOT/'examples/submission-film/project.json');board=read(ROOT/'examples/submission-film/storyboard.json');mapping={}
for old,row in base['sourceFiles'].items():
    path=ROOT/row['path']
    if sha(path)!=row['sha256']:raise ValueError('A reviewed base-film source changed: '+row['path'])
    mapping[old]=asset(path)['id']
for shot in base['shots']:
    if shot.get('assetId'):shot['assetId']=mapping[shot['assetId']]
for sound in base['audio']:sound['assetId']=mapping[sound['assetId']]
source=ROOT/'examples/submission-film/media'
canvas=asset(source/'type-canvas.png');cue=asset(MEDIA/'ui-cue.jpg');compare=asset(MEDIA/'ui-compare.jpg');agent=asset(MEDIA/'ui-agent.mp4')
image=asset(source/'ui-image.png');qwen=asset(source/'ui-character-prompt.mp4');matte=asset(MEDIA/'subject-matte-frame.png');human=asset(ROOT/'examples/character-replacement/result.mp4')
reveal_path=MEDIA/'ui-reveal.mp4'
if not reveal_path.exists():
    if not args.capture_pass:parser.error('Record the real judges-project reveal before exporting the final pass.')
    reveal_path=source/'ui-reveal.mp4'
reveal=asset(reveal_path)
shots=[];titles=[];audio=[];ledger=[];original_titles=set();voices=[]
def timeline(cuts):
    cursor=0;previous=0;result=[]
    for index,shot in enumerate(cuts):
        count=round(shot['end']*24)-round(shot['start']*24);overlap=min(round(shot.get('dissolve',0)*24),count//2,previous//2) if index else 0
        start=cursor-overlap;cursor=start+count;previous=count;result.append({'start':start/24,'end':cursor/24})
    return result
def picture(item,length,start=0):
    if length<.25 or start+length>item['duration']+.001:raise ValueError('A technical shot needs valid, unrepeated source coverage: '+item['name'])
    return {'assetId':item['id'],'sha256':item['sha256'],'start':start,'end':start+length}
def title(text,start,end,style='caption',position='bottom',size=42,animation='fade',color='#ffffff',motion=.65):
    if not .25<=end-start or len(text)>240:raise ValueError('Use a readable, bounded title.')
    titles.append({'id':str(uuid.uuid5(uuid.NAMESPACE_URL,f'aftertake-judges:{text}:{start}')),'text':text,'start':start,'end':end,'style':style,'position':position,'animation':animation,'fontSize':size,'color':color,'motionDuration':motion})
new_beats=read(OUT/'beats.json')
def technical():
    for beat in new_beats:
        voice=next((a for a in assets if a.get('narration',{}).get('text')==beat['text'] and a['narration'].get('voice')=='af_heart' and a['narration'].get('speed')==1.05),None)
        if not voice:voice=api('/api/films/narration',{'text':beat['text'],'voice':'af_heart','speed':1.05});assets.append(voice)
        path=MEDIA/('voice-'+beat['name']+'.wav')
        with urllib.request.urlopen(BASE+voice['url']) as response:path.write_bytes(response.read())
        if sha(path)!=voice['sha256']:raise ValueError('A measured voice changed.')
        files[voice['id']]={'path':path.relative_to(ROOT).as_posix(),'sha256':voice['sha256']};voices.append(voice)
        length=math.ceil(max(beat['minimumHold'],voice['duration']+.4)*24)/24;name=beat['name'];first=len(shots)
        if name=='cue-system':cuts=[picture(cue,length)]
        elif name=='ltx-composite':
            video=min(3,length-1.5);case=next(c for c in read(ROOT/'examples/manifest.json')['cases'] if c['slug']=='coastal-kingdom')
            cuts=[picture(compare,length-video),{'renderId':case['renderId'],'sha256':sha(ROOT/'examples'/case['result']),'start':1,'end':1+video}]
        elif name=='reference-models':
            measured=beat['visualCuts']
            if measured['voiceSHA256']!=voice['sha256']:raise ValueError('Retime the model pictures against this newly generated voice before exporting.')
            qwen_start,wan_start=measured['times']
            if not 0<qwen_start<wan_start<length or any(abs(t*24-round(t*24))>.0001 for t in measured['times']):raise ValueError('Use ordered, frame-aligned model picture cuts.')
            qwen_length=wan_start-qwen_start
            cuts=[picture(image,qwen_start),picture(qwen,qwen_length,4.25-qwen_length),picture(human,length-wan_start)]
        elif name=='subject-matte':cuts=[picture(matte,length-human['duration']),picture(human,human['duration'])]
        elif name=='agent-editing':cuts=[picture(agent,length)]
        else:cuts=[picture(canvas,length)]
        cuts[0]['dissolve']=4/24 if name=='cue-system' else 3/24;shots.extend(cuts);times=timeline(shots);start=times[first]['start'];end=times[-1]['end'];voice_start=start+.12
        audio.append({'assetId':voice['id'],'sha256':voice['sha256'],'start':voice_start,'sourceStart':0,'sourceEnd':voice['duration'],'volume':1})
        caption=beat.get('caption',beat['text']);title(caption,voice_start,end-.08)
        tags={'cue-system':'ONE CUE · SPACE + TIME + PROTECTION','ltx-composite':'LTX-2.5 · MASK GUIDANCE + SOURCE COMPOSITE','reference-models':'Z-IMAGE TURBO → QWEN IMAGE EDIT → WAN ANIMATE 2','subject-matte':'SAM 2.1 · TRACKED FOREGROUND PROTECTION','agent-editing':'LOCAL MCP · INSPECT / VOICE / PLAN / EXPORT / REVIEW','build-stack':'LOCAL UI · OPEN-WEIGHT JOBS · NATIVE FINISHING','contribution':'OPEN WEIGHTS · SOURCE CONTROL · EDITABLE PROVENANCE'}
        tag_end=times[first+1]['start'] if name=='subject-matte' else end-.08
        title(tags[name],start+.12,tag_end,'kicker','top',25,color='#d5e991')
        if name=='build-stack':title('REACT + TYPESCRIPT\nCOMFY SDK\nPYAV + FFMPEG',start+.12,end-.12,'headline','center',64,'build',motion=1.5)
        if name=='contribution':title('ONE OPEN CHAIN.',start+.12,end-.12,'headline','center',112,'build',motion=1.2)
        if name=='subject-matte':
            cut=times[first+1];title('Head-turn fidelity remains limited.',cut['start']+.12,cut['end']-.08,'kicker','top',24,color='#d5e991')
        ledger.append({'name':name,'start':start,'end':end,'spokenText':beat['text'],'voiceStart':voice_start,'voiceEnd':voice_start+voice['duration'],'caption':caption,'shotNumbers':list(range(first+1,len(shots)+1)),'visual':name,'placeholder':False,**({'visualCuts':beat['visualCuts']} if 'visualCuts' in beat else {})})
        print(name+': '+str(round(length,3))+'s',flush=True)
for index,beat in enumerate(board['beats']):
    if beat['name']=='sdk':technical();continue
    first=len(shots);cuts=[copy.deepcopy(base['shots'][n-1]) for n in beat['shotNumbers']]
    if beat['name']=='reveal':cuts=[picture(reveal,cuts[0]['end']-cuts[0]['start'])|{'dissolve':cuts[0].get('dissolve',0)}]
    shots.extend(cuts);times=timeline(shots);start=times[first]['start'];end=times[-1]['end'];delta=start-beat['start']
    sound=copy.deepcopy(base['audio'][index]);sound['start']+=delta;audio.append(sound)
    for layer in base['titles']:
        if abs(layer['start']-(beat['start']+.12))<.001:
            copied=copy.deepcopy(layer);copied['start']+=delta;copied['end']+=delta;titles.append(copied);original_titles.add(layer['id'])
    ledger.append({**beat,'start':start,'end':end,'voiceStart':beat['voiceStart']+delta,'voiceEnd':beat['voiceEnd']+delta,'shotNumbers':list(range(first+1,len(shots)+1))})
credits=copy.deepcopy(base['shots'][-1]);old_credits=timeline(base['shots'])[-1]['start'];shots.append(credits);new_credits=timeline(shots)[-1]['start']
for layer in base['titles']:
    if layer['id'] not in original_titles and layer['start']>=old_credits:
        copied=copy.deepcopy(layer);copied['start']+=new_credits-old_credits;copied['end']+=new_credits-old_credits
        if copied['style']=='kicker':copied['text']='FOOTAGE · MICHAEL BURROWS + DEAN DIEMERT / PEXELS\nTEARS OF STEEL · BLENDER FOUNDATION · CC BY 3.0\nZ-IMAGE · QWEN · WAN · LTX · SAM · KOKORO\nCOMFY SDK · MCP · REACT / TS · PYAV / FFMPEG\nFictional coffee concept · Generation waits omitted'
        if len(copied['text'])>240:raise ValueError('Keep credits within the native title limit.')
        titles.append(copied)
duration=timeline(shots)[-1]['end']
if not args.capture_pass:
    receipt=read(OUT/'capture-receipts.json').get('reveal',{})
    if abs(receipt.get('projectDuration',-1)-duration)>.0001 or receipt.get('sha256')!=sha(reveal_path):
        parser.error('Capture this exact project duration in the native editor before the final export; use --capture-pass while preparing it.')
if duration>120 or len(shots)>48 or len(audio)>32:raise ValueError('The judges cut exceeds its actual native/contest limits.')
for beat in ledger:
    if beat['voiceEnd']>beat['end']-(.1 if beat['name'].startswith('ad-') else .15):raise ValueError('A complete voice does not fit its paired picture: '+beat['name'])
project={'format':'aftertake-film/2','name':'Aftertake — how it works / judges review 1','aspect':'landscape','shots':shots,'titles':titles,'audio':audio,'sourceVolume':0,'normalizeAudio':True,'sourceFiles':files,
    'notes':'Actual app captures and verified local outputs. Original 44-second review stays unchanged. Technical model roles and the contribution are explicitly narrated. Generation waits omitted. '+('Capture pass: replace the reveal before export.' if args.capture_pass else 'Fresh judges-project editor reveal. Not submitted; Jay reviews and submits.')}
api('/api/films/resolve',project);save(OUT/'project.json',project);save(OUT/'storyboard.json',{'status':'capture pass' if args.capture_pass else 'review cut','duration':duration,'beats':ledger});save(OUT/'voices.json',voices)
(OUT/'narration.txt').write_bytes(('\n\n'.join(f"{b['voiceStart']:.3f}s — {b['voiceEnd']:.3f}s\n{b['spokenText']}" for b in ledger)+'\n').encode())
print(f'Prepared {duration:.3f}s, {len(shots)} cuts, {len(titles)} titles and {len(audio)} complete voices. Import in Film; record its reveal before the final pass.')
