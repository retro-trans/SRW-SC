"""Analyze speech in the local PS2 movie without writing any extracted audio."""
from pathlib import Path
import struct, json, sys
import numpy as np
def pcm(v):
    p=0
    samples=bytearray()
    while p<len(v):
        assert v[p:p+3]==b'\0\0\1',hex(p)
        i=v[p+3]
        if i==185:break
        if i==186:
            p+=14+(v[p+13]&7)
            continue
        length=int.from_bytes(v[p+4:p+6],'big')+6
        if i==189:
            off=9+v[p+8]+4
            assert v[p+off-3:p+off]==b'\xa0\0\0'
            samples+=v[p+off:p+length]
        p+=length
    assert samples[:4]==b'SShd' and samples[32:36]==b'SSbd'
    assert struct.unpack_from('<IIII',samples,8)==(1,48000,2,512)
    assert len(samples)==40+struct.unpack_from('<I',samples,36)[0]
    return np.frombuffer(samples,dtype='<i2',offset=40).reshape(-1,2,256).mean(axis=1).ravel()/32768
if __name__=='__main__':
    a=pcm(Path('work/source/SRWR0.PSS').read_bytes())
    print('seconds',len(a)/48000,flush=True)
    import faster_whisper
    model=faster_whisper.WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
    words,info=model.transcribe(a.reshape(-1,3).mean(axis=1).astype('float32'),language='ja',beam_size=3,condition_on_previous_text=False,vad_filter=False)
    out=[]
    for s in words:
        out.append([s.start,s.end,s.text,round(s.avg_logprob,2)])
        Path('work/source/movie-voice.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    print(len(out))

