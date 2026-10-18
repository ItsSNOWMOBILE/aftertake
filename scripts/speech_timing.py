"""Map Kokoro's model-duration phonemes back to written words conservatively."""
import re


def spoken_words(text, timings, phonemize, duration):
    words=re.findall(r'\S+',text)
    groups=[];current=[]
    for item in timings:
        if item.phoneme.isspace():
            if current:groups.append(current);current=[]
        else:current.append(item)
    if current:groups.append(current)
    # eSpeak can expand one written unit (20%) into several spoken units. Use
    # the same tokenizer to measure that expansion; never distribute by letters.
    counts=[len(phonemize(word).split()) for word in words]
    if not words or any(count==0 for count in counts) or sum(counts)!=len(groups):
        raise ValueError('Written words do not map reliably to the spoken phoneme groups. Use clean captions or simplify punctuation.')
    result=[];at=0
    for word,count in zip(words,counts):
        selected=[item for group in groups[at:at+count] for item in group]
        sounded=[item for item in selected if item.phoneme not in '.,!?;:…—–-()[]{}\"\'']
        if not sounded:raise ValueError('A written unit has no spoken phonemes.')
        start=max(0,float(sounded[0].start));end=min(duration,float(sounded[-1].end))
        if not 0<=start<end<=duration or result and start<result[-1]['end']-1e-6:
            raise ValueError('The voice model returned unusable word timing.')
        result.append({'text':word,'start':start,'end':end});at+=count
    return result
