# GitHub 仓库 https://github.com/dokiouo/network-lab2-learning
# 实验三 https://github.com/dokiouo/network-lab2-learning/tree/main/lab3
# 使用独立子进程运行三端，把原始输出分别留在每组目录。
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import time
import zipfile
import struct
import filecmp

root = Path(__file__).resolve().parent
base = Path(tempfile.mkdtemp(prefix='udp_', dir=root))
print(base, flush=True)
txt = base/'sample.txt'
txt.write_bytes(b''.join((f'{i:04d} UDP stop and wait'.ljust(63)+'\n').encode() for i in range(800)))
# 生成一张小型 24 位 BMP 色阶图，包含零字节和非 ASCII 字节。
bmp = base/'color.bmp'
pixels = bytes(v for y in range(64) for x in range(64) for v in (x*4,y*4,128))
bmp.write_bytes(struct.pack('<2sIHHIIiiHHIIiiII', b'BM',54+len(pixels),0,0,54,40,64,64,1,24,0,len(pixels),0,0,0,0)+pixels)
archive = base/'sample.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for file in (txt,bmp):
        z.write(file,'samples/'+file.name)

def test(name, file=txt, *options):
    folder = base/name
    folder.mkdir()
    processes = []
    def start(script, *args):
        log = folder/(script+'.log')
        with log.open('wb') as stream:
            proc = sp.Popen([sys.executable,'-u',root/(script+'.py'),*args],cwd=folder,stdout=stream,stderr=sp.STDOUT)
        processes.append(proc)
        return proc, log
    try:
        echo = name == 'T0'
        services = [('echo' if echo else 'udpserver',()), ('channel',options)]
        if name == 'L5':
            services = [('relay',()), ('udpserver',('--relay',))]
        for script, args in services:
            proc, log = start(script,*args)
            for _ in range(200):
                if proc.poll() is not None:
                    raise RuntimeError(log.read_text())
                if 'ready' in log.read_text():
                    break
                time.sleep(.02)
            else:
                raise TimeoutError(script)
        client, log = start('hello') if echo else start('udpclient', file, *(['--l1'] if name=='L1' else ['--relay'] if name=='L5' else []))
        if client.wait(timeout=120):
            raise RuntimeError(log.read_text())
        time.sleep(.15)
        if not echo:
            result = folder/'received'/file.name
            if not filecmp.cmp(file,result,shallow=False):
                raise ValueError(name)
            if file == archive:
                with zipfile.ZipFile(result) as z:
                    assert z.testzip() is None
        print(name,log.read_text().splitlines()[-2:],flush=True)
    finally:
        for proc in processes:
            if proc.poll() is None:
                proc.terminate()
            proc.wait()

test('T0')
test('L1')
test('L2')
test('loss',txt,'--loss','0.05')
test('reorder',txt,'--reorder','0.2')
test('last',txt,'--drop-ack','50')
test('L3',bmp)
test('L4',archive)
test('L5',bmp)
