# GitHub 仓库 https://github.com/dokiouo/network-lab2-learning
# 实验三 https://github.com/dokiouo/network-lab2-learning/tree/main/lab3
import socket
from protocol import CHANNEL
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as c:
    c.settimeout(2)
    c.sendto(b'hello', CHANNEL)
    reply = c.recvfrom(1024)
    print(reply)
    assert reply == (b'hello', CHANNEL)
