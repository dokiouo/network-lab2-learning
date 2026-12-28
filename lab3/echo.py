# GitHub 仓库 https://github.com/dokiouo/network-lab2-learning
# 实验三 https://github.com/dokiouo/network-lab2-learning/tree/main/lab3
# T0 先单独验证双向通路。
import socket
from protocol import SERVER
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    s.bind(SERVER)
    print('echo ready')
    data, addr = s.recvfrom(1024)
    print(data, addr)
    s.sendto(data, addr)
