实验3 UDP socket 文件传输
Python 3.9 或更高版本，只使用标准库。所有端口限本机回环地址。

自动测试
解压后在本目录运行 python3 run.py（Windows 下可用 python run.py）。
先关闭手动启动的实验程序。脚本依次运行回声、L1、L2、丢包、乱序、末块确认丢失、L3、L4 和 L5。
每次生成新的 udp_ 开头的文件夹，保存样本、各端日志和收到的文件。公开版默认种子为 0。设置环境变量 LAB_SEED 为学号可复现实验。手动运行前请把下文的 results 换成自动测试生成的 udp_ 开头的目录名。
脚本会按字节比较两端文件，另检查 ZIP 内所有条目的 CRC。信道参数在 channel.py 开头，命令行选项优先。

分步运行
在三个终端分别进入本目录，按顺序执行以下命令。
python3 udpserver.py
python3 channel.py --loss 0.05
python3 udpclient.py results/sample.txt

无损时去掉 --loss 0.05。单独测乱序时换成 --reorder 0.2，单独丢一次末块确认用 --drop-ack 50。
L1 无损时在客户端命令末尾加 --l1。L3、L4 用 results/color.bmp 或 results/sample.zip 替换文本路径。
L1 不重传，丢包会导致接收端一直等待。L2 若对端一直不可达会每隔两秒重试，可用 Ctrl+C 中止。
每次只传一个文件。完成后用 Ctrl+C 停掉信道和接收端，再重启两者。接收端保留监听以便补发末块确认。
接收结果在当前目录的 received 下。再次传同名文件前请移走旧文件，程序拒绝覆盖。

L5 双客户端转发
依次在三个终端运行，接收客户端复用 udpserver.py 的写文件和确认逻辑。
python3 relay.py
python3 udpserver.py --relay
python3 udpclient.py results/color.bmp --relay
此模式使用 9010 端口，不经过只支持单客户端的 channel.py。
