#!/usr/bin/env python3
"""2단 검수의 정적 부분 — PC 판과 안드로이드를 맞대어 빠진 것 후보를 뽑는다.

쓰기:  python3 gap_audit.py <저장소 루트> <안드로이드 csproj> <설정.json>
설정.json 예:
{
  "pc_globs": ["Game.Engine/**/*.cs", "Game.UI/**/*.cs"],          # 게임 쪽 PC 소스
  "android_dir": "App.Android",                                     # 안드로이드 전용 소스 폴더
  "forks": [["Game.UI/Views/MapWindow.cs", "App.Android/Map/MapWindow*.cs"]],   # 갈라 만든 파일 쌍
  "shim_globs": ["App.Android/Wpf/*.cs", "App.Android/Engine/*Shim*.cs"]       # WPF 대용 계층
}
출력: 미연결 파일 / 정적 훅 대입 비교 / 갈라진 파일의 PC 전용 메서드·본문 줄 / 빈 대용 함수 중 게임이 부르는 것 / "아직" 표시.
판정은 사람(Claude)이 한다 — 이 목록은 후보일 뿐이다.
"""
import sys, os, re, glob, json
R, P, cfgp = sys.argv[1:4]; os.chdir(R)
cfg = json.load(open(cfgp, encoding='utf-8'))
x = open(P, encoding='utf-8-sig').read(); pdir = os.path.dirname(os.path.abspath(P))
linked = {os.path.relpath(os.path.normpath(os.path.join(pdir, f.replace('\\', '/'))), R) for f in re.findall(r'<Compile Include="([^"]+)"', x)}
android = {f for f in glob.glob(cfg['android_dir'] + '/**/*.cs', recursive=True) if '/obj/' not in f}
pc = {f for g in cfg['pc_globs'] for f in glob.glob(g, recursive=True) if '/obj/' not in f and '/bin/' not in f}
read = lambda f: open(f, encoding='utf-8-sig', errors='replace').read()
build = linked | android
btxt = {f: read(f) for f in build if os.path.exists(f)}

print('== 1. 미연결 PC 파일 (안드로이드 대체 클래스가 있는지 함께)')
for f in sorted(pc - linked):
    cls = re.findall(r'\b(?:class|struct|record|enum|interface)\s+(\w+)', read(f))
    alt = [c for c in cls if any(re.search(r'\b(class|struct|record|enum)\s+%s\b' % c, t) for t in btxt.values())]
    print(f'  {f}  클래스 {cls[:4]}  안드로이드 대체 {alt[:4]}')

print('\n== 2. 정적 훅 (public static Func/Action 속성) 과 대입 위치')
alltxt = {f: read(f) for f in glob.glob('**/*.cs', recursive=True) if '/obj/' not in f}
for f, t in btxt.items():
    for name in re.findall(r'public static (?:Func|Action)<[^;{]*?>\??\s+(\w+)\s*\{', t):
        pcset = [g for g, s in alltxt.items() if re.search(r'\b%s\s*=(?!=)' % name, s) and g not in build]
        anset = [g for g, s in btxt.items() if re.search(r'\b%s\s*(=|\{ get; set; \} =)(?!=)' % name, s)]
        print(f'  {name} ({f})  PC 대입 {pcset[:3]}  안드로이드 대입 {anset[:3]}')

def methods(t): return set(re.findall(r'^\s*(?:public|private|internal|protected)[^=;(\n]*?\s(\w+)\s*\(', t, re.M))
def bodies(t):
    d = {}
    for m in re.finditer(r'^    (?:public|private|internal|protected)[^\n=;]*?\s(\w+)\s*\([^)]*\)[^\n;{]*\n    \{\n(.*?)\n    \}\n', t, re.M | re.S):
        d.setdefault(m[1], []).append([l.strip() for l in m[2].split('\n') if l.strip() and not l.strip().startswith('//')])
    return d
print('\n== 3. 갈라 만든 파일 대조')
for pcf, ang in cfg.get('forks', []):
    a = read(pcf); b = ''.join(read(f) for f in glob.glob(ang))
    print(f'  [{pcf}] PC 에만 있는 메서드: {" ".join(sorted(methods(a) - methods(b)))}')
    ba, bb = bodies(a), bodies(b)
    for k in sorted(set(ba) & set(bb)):
        if len(ba[k]) == 1 and len(bb[k]) == 1:
            only = [l for l in ba[k][0] if l not in bb[k][0]]
            if only: print(f'    {k}: PC 에만 {len(only)}줄 — ' + ' / '.join(l[:60] for l in only[:3]))

print('\n== 4. 빈 대용 함수 중 게임 코드가 부르는 것')
game = {f: t for f, t in btxt.items() if not any(f in glob.glob(g) for g in cfg['shim_globs'])}
for g in cfg['shim_globs']:
    for f in glob.glob(g):
        for i, l in enumerate(read(f).split('\n'), 1):
            m = re.search(r'(?:public|internal)[^(=]*?\s(\w+)\s*\([^)]*\)\s*(\{\s*\}|=>\s*(?:default|null|false)\s*;)', l)
            if m and m[1][0].isupper():
                users = [u for u, t in game.items() if re.search(r'\.%s\s*\(' % m[1], t)]
                if users: print(f'  {f}:{i} {m[1]}  ← {[os.path.basename(u) for u in users[:4]]}')

print('\n== 5. "아직/미구현/TODO" 표시 중 PC 판에 같은 문구가 없는 것')
pctxt = '\n'.join(read(f) for f in pc)
for f in sorted(android):
    for i, l in enumerate(read(f).split('\n'), 1):
        if re.search(r'아직|미구현|TODO|FIXME|not yet|NotImplemented', l):
            key = l.strip()[:40]
            if key and key not in pctxt: print(f'  {f}:{i} {l.strip()[:110]}')
