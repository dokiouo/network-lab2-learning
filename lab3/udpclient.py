# GitHub 仓库 https://github.com/dokiouo/network-lab2-learning
# 实验三 https://github.com/dokiouo/network-lab2-learning/tree/main/lab3
# 实验三  UDP 文件发送端
# 先启动 udpserver.py 和 channel.py，再运行本程序。
import argparse
import json
import socket
import time
from pathlib import Path
from protocol import BLOCK, CHANNEL, digest, pack, unpack

from relay import RELAY, register

def send_file(path, l1, relay=False):
    target = RELAY if relay else CHANNEL
    size = path.stat().st_size
    count = (size + BLOCK - 1) // BLOCK
    # 头块只发元数据。文件名只取最后一段，避免发送本地目录。
    meta = dict(name=path.name, size=size, count=count, l1=l1)
    start = time.monotonic()
    retries = acks = sent = 0
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s, path.open('rb') as f:
        if relay:
            register(s, 0)
        for n in range(count + 1):
            body = json.dumps(meta).encode() if n == 0 else f.read(BLOCK)
            packet = pack(b'H' if n == 0 else b'D', n, body)
            # 同一块的所有重传使用原报文，只有确认之后才读下一块。
            while True:
                s.sendto(packet, target)
                sent += 1
                print('发送', n)
                if l1:
                    # L1 只做限速，避免本机缓冲区瞬间被写满。
                    time.sleep(0.002)
                    break
                end = time.monotonic() + 2
                try:
                    # 迟到的旧 ACK 不能确认当前块，也不能重置计时器。
                    while True:
                        remaining = end - time.monotonic()
                        if remaining <= 0:
                            raise socket.timeout()
                        s.settimeout(remaining)
                        reply, addr = s.recvfrom(65535)
                        if addr == target and unpack(reply) == (b'A', n, b''):
                            acks += 1
                            print('ACK', n)
                            break
                    break
                except socket.timeout:
                    retries += 1
                    print('超时重传', n)
    print(f'数据块={count} 发送总数(含头块及重传)={sent} ACK={acks} 重传={retries} 耗时={time.monotonic()-start:.4f}s')
    print('MD5', digest(path))

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('file', type=Path)
    p.add_argument('--l1', action='store_true')
    p.add_argument('--relay', action='store_true')
    args = p.parse_args()
    send_file(args.file, args.l1, args.relay)
