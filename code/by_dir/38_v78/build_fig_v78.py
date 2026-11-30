"""v78: rebuild exp2story_a / exp2story_b (HTML v78 slides 161, 162 = v77 159, 160) with the existing builder
31_figures/build_contrib.py, only changing the printed slide references (v69 numbering -> v78). Output: 38_v78/fig/."""
import sys, re, json
F = '/home/zhang.zhiqi2/jlens_work/31_figures/'
sys.path.insert(0, F)
import contrib_data as D
MAP = {'7': '7', '68': '71', '41': '42', '24': '25', '77': '81', '51': '53', '81': '85', '101-1': '105', '73': '76', '80': '84',
       '78': '82', '79': '83', '43': '44–45', '95': '99', '96': '100', '104': '109', '52': '55', '97': '101', '94-3': '98',
       '99': '103', '114': '119', '33': '34', '122': '127', '123': '128'}
stars = [r for r in D.ROWS if r[4] and r[5]]
assert sorted(r[0] for r in stars) == sorted(MAP), sorted(set(r[0] for r in stars) ^ set(MAP))
D.ROWS[:] = [((MAP[r[0]],) + tuple(r[1:])) if (r[4] and r[5]) else r for r in D.ROWS]
src = open(F + 'build_contrib.py').read()
src = src.replace("OUT = 'deck16x9/'", "OUT = '/home/zhang.zhiqi2/jlens_work/38_v78/fig/'")
src = src.replace('\noverview()\n', '\n')          # the overview grid prints no slide numbers: not rebuilt
assert "OUT = '/home/" in src
exec(compile(src, 'build_contrib.py', 'exec'))
json.dump(MAP, open('/home/zhang.zhiqi2/jlens_work/38_v78/fig/slide_ref_map_v69_v78.json', 'w'), indent=0, ensure_ascii=False)
