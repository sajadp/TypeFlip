from pathlib import Path
import re,json

MAPS=json.loads((Path(__file__).resolve().parents[1]/'extension/layouts.json').read_text('utf8'))
MAPS['Persian']['R']='ريال'
MAPS['Persian Standard']['$']='ریال'
MAPS['Arabic 101'].update(b='لا',T='لإ',G='لأ',B='لآ')
PROTECTED=re.compile(r"""(?i)(?:https?://|www\.|[a-z]:[\\/]|\\\\|[./~]+/|\+?\d[\d()-]{6}|\S+@\S+\.|[\w-]+(?:\.[\w-]+)+|\w+\(|\w+[_=])\S*|[\d()+-]+|[^\s]*[<>={}][^\s]*""")
WORDS=set("a an the is this that it and or in of for on to at from by with my your i you we he she they are was be as do not can have has hi hello world thank thanks good morning please how what where when why yes no ok test typeflip windows word excel file link email web site google chrome python code api ai chatgpt openai".split())

def convert(text,layout='Persian',mode='smart',caps=True):
    forward=MAPS[layout]
    reverse={v:k for k,v in reversed(list(forward.items()))}
    if layout.startswith('Persian'):
        reverse.update(zip('۰۱۲۳۴۵۶۷۸۹','0123456789'))
    # Turkish shares the Latin alphabet. Prefer one direction for a
    # whole selection when distinctive Turkish letters provide evidence.
    turkish=layout.startswith('Turkish')
    turkish_back=turkish and any(c in 'ıİşŞğĞüÜçÇöÖ' for c in text)
    def token(m):
        s=m[0]
        if mode=='smart' and (PROTECTED.fullmatch(s) or (not turkish and s.strip('.,!?():;').lower() in WORDS)):
            return s
        if mode=='smart' and re.search('[a-zA-Z]',s) and re.search('[آ-یа-яА-Я]',s):
            return s
        back=mode=='back' or (mode!='forward' and (turkish_back or any(ord(c)>127 and c in reverse for c in s)))
        if back:
            for a,b in reverse.items():
                if len(a)>1:s=s.replace(a,b)
            return ''.join(reverse.get(c,c) if c not in '\u200c\u200d' else c for c in s)
        if caps and layout.startswith('Persian') and len(s)>1 and (s.isupper() or s.istitle()):
            s=s.lower()
        return ''.join(forward.get(c,c) for c in s)
    if mode=='smart':
        return ''.join(part if i%2 else re.sub(r'\S+',token,part)
                       for i,part in enumerate(re.split(r'(```[\s\S]*?```|`[^`]*`)',text)))
    return re.sub(r'\S+',token,text)
