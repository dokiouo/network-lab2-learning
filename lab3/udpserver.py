# GitHub 仓库 https://github.com/dokiouo/network-lab2-learning
# 实验三 https://github.com/dokiouo/network-lab2-learning/tree/main/lab3
# 实验三  UDP 文件接收端
# 每次启动接收一个文件。完成后继续监听，处理最后一个 ACK 丢失的情况。
import json
import socket
from pathlib import Path
from protocol import BLOCK, CHANNEL, SERVER, digest, pack, unpack

import sys
from relay import RELAY, register

def receive(folder, relay=False):
    target = RELAY if relay else CHANNEL
    folder.mkdir(parents=True, exist_ok=True)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        if relay:
            register(s, 1)
        else:
            s.bind(SERVER)
        print('receiver ready' if relay else 'server ready', s.getsockname())
        # 首次收到头块后建立文件。后续重复头块不能再打开或清空它。
        while True:
            packet, addr = s.recvfrom(65535)
            msg = unpack(packet)
            if addr == target and msg and msg[:2] == (b'H', 0):
                meta = json.loads(msg[2])
                break
        size, count, l1 = meta['size'], meta['count'], meta['l1']
        name = Path(meta['name']).name
        if name in ('', '.', '..') or size < 0 or count != (size+BLOCK-1)//BLOCK:
            raise ValueError('头块信息错误')
        path = folder / name
        expected = 1
        # 使用独立目录且拒绝覆盖已有结果。
        with path.open('xb') as out:
            print('头块', meta)
            if not l1:
                s.sendto(pack(b'A', 0), addr)
            while expected <= count:
                packet, addr = s.recvfrom(65535)
                msg = unpack(packet)
                if addr != target or not msg:
                    continue
                kind, n, body = msg
                if l1:
                    if kind == b'D':
                        out.write(body)
                        print('到达写入', n)
                        expected += 1
                    continue
                # 可靠模式下只写期望块。已收过的块只补 ACK。
                if kind == b'D' and n == expected:
                    if len(body) != min(BLOCK, size-(n-1)*BLOCK):
                        continue
                    out.write(body)
                    out.flush()
                    print('写入', n)
                    expected += 1
                elif (kind == b'H' and n == 0) or (kind == b'D' and 0 < n < expected):
                    print('重复跳过', n)
                else:
                    continue
                s.sendto(pack(b'A', n), addr)
        print('完成', path, path.stat().st_size, 'MD5', digest(path))
        # 已经关闭文件，仍能补发确认。下一次实验用 Ctrl+C 停止后重启。
        while not l1:
            packet, addr = s.recvfrom(65535)
            msg = unpack(packet)
            if addr == target and msg and msg[:2] == (b'D' if count else b'H', count):
                print('末块重复跳过', count)
                s.sendto(pack(b'A', count), addr)

if __name__ == '__main__':
    try:
        receive(Path('received'), '--relay' in sys.argv)
    except KeyboardInterrupt:
        pass
