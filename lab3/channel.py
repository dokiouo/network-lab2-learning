# GitHub 仓库 https://github.com/dokiouo/network-lab2-learning
# 实验三 https://github.com/dokiouo/network-lab2-learning/tree/main/lab3
# 根据实验三附录的 channel.py 整理，保留原来的随机抽样顺序。
# 文件头是默认值。复现实验时也可以用命令行覆盖，避免反复改源码。
import random
import socket
import threading
import argparse

loss = 0.0
delay = 0
reorder = 0.0
dup = 0.0
import os
# 复现实验时通过环境变量指定个人种子。
seed = int(os.environ.get("LAB_SEED", "0"))
listen_port = 9000
server_port = 9001

p = argparse.ArgumentParser()
p.add_argument('--loss', type=float, default=loss)
p.add_argument('--delay', type=float, default=delay)
p.add_argument('--reorder', type=float, default=reorder)
p.add_argument('--dup', type=float, default=dup)
# 只用在末块 ACK 单独丢失的对照实验中。
p.add_argument('--drop-ack', type=int)
a = p.parse_args()
rng = random.Random(seed)
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(('127.0.0.1', listen_port))
server = ('127.0.0.1', server_port)
client = None
dropped = 0
print('channel ready', seed, a)
while True:
    data, addr = s.recvfrom(65535)
    # 一个信道进程只对应一个客户端。换客户端时重启信道。
    if client is None:
        client = addr
    dest = server if addr == client else client
    label = data[:1].decode('ascii','replace') + str(int.from_bytes(data[1:5],'big'))
    if a.drop_ack is not None and label == 'A'+str(a.drop_ack):
        print('定向丢弃', label)
        a.drop_ack = None
        continue
    # 两个方向都可能丢包，丢包之后不再抽取重复和乱序概率。
    if rng.random() < a.loss:
        dropped += 1
        print('丢弃', label, '累计', dropped)
        continue
    if rng.random() < a.dup:
        s.sendto(data, dest)
    wait = a.delay / 1000
    if rng.random() < a.reorder:
        wait += rng.uniform(0.03, 0.12)
        print('延迟', label, round(wait,4))
    # 单独用定时器，后续报文仍然可以先到。
    if wait > 0:
        threading.Timer(wait, s.sendto, (data, dest)).start()
    else:
        s.sendto(data, dest)
