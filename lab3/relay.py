# GitHub 仓库 https://github.com/dokiouo/network-lab2-learning
# 实验三 https://github.com/dokiouo/network-lab2-learning/tree/main/lab3
# L5 选做。两个客户端先登记自己的地址，服务端只转发，不落盘。
import socket
from protocol import pack, unpack

RELAY = ('127.0.0.1', 9010)

def register(s, role):
    # R0 表示发送端，R1 表示接收端，K 表示登记成功。
    s.settimeout(2)
    s.sendto(pack(b'R', role), RELAY)
    if s.recvfrom(65535) != (pack(b'K', role), RELAY):
        raise RuntimeError('注册失败')
    s.settimeout(None)
    print('已注册',role)

def serve():
    clients = {}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(RELAY)
        print('relay ready')
        while True:
            packet, addr = s.recvfrom(65535)
            msg = unpack(packet)
            if not msg:
                continue
            kind, n, body = msg
            if kind == b'R' and n in (0,1):
                clients[n] = addr
                s.sendto(pack(b'K', n), addr)
                print('注册',n,addr)
            elif len(clients) == 2:
                # 转发头块和数据块，反方向只转发确认。
                if addr == clients[0] and kind in (b'H',b'D'):
                    s.sendto(packet, clients[1])
                    print('转发',kind,n)
                elif addr == clients[1] and kind == b'A':
                    s.sendto(packet, clients[0])
                    print('转发 ACK',n)

if __name__ == '__main__':
    try:
        serve()
    except KeyboardInterrupt:
        pass
