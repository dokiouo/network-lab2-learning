# GitHub 仓库 https://github.com/dokiouo/network-lab2-learning
# 实验三 https://github.com/dokiouo/network-lab2-learning/tree/main/lab3
# 报文采用网络字节序。类型占 1 字节，块号占 4 字节，长度占 2 字节。
import struct
import hashlib

HEADER = struct.Struct('!cIH')
BLOCK = 1024
CHANNEL = ('127.0.0.1', 9000)
SERVER = ('127.0.0.1', 9001)

def pack(kind, number, body=b''):
    return HEADER.pack(kind, number, len(body)) + body

def unpack(packet):
    if len(packet) < HEADER.size:
        return None
    kind, number, size = HEADER.unpack_from(packet)
    body = packet[HEADER.size:]
    # 长度字段只计算有效载荷，尾块可以不足 1024 字节。
    if len(body) != size:
        return None
    return kind, number, body

def digest(path):
    # 按实验要求比较两端文件的 MD5。
    h = hashlib.md5()
    with path.open('rb') as f:
        for part in iter(lambda: f.read(65536), b''):
            h.update(part)
    return h.hexdigest()
