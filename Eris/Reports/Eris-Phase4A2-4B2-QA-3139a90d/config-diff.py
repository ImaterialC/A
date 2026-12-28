import json, pathlib
def flat(data,prefix=''):
    out={}
    for key,value in data.items():
        full=prefix+key
        if isinstance(value,dict): out.update(flat(value,full+'.'))
        else: out[full]=value
    return out
def check(cat, a, b):
    old,new=(flat(json.loads(pathlib.Path(f'config-{cat}-{phase}.json').read_text())) for phase in (a,b))
    return {k:[old.get(k,'<missing>'),new.get(k,'<missing>')] for k in sorted(old.keys() | new.keys()) if old.get(k,'<missing>')!=new.get(k,'<missing>')}
for cat in ('basic','graphics','debug','story','appearance'):
    print(cat, 'reset',check(cat,'before','reset'),'undo residual',check(cat,'before','undo'))
print('Target FPS off click',check('graphics','before','dim-click'))
