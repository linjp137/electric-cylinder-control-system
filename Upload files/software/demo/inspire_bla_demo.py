import serial  # 调用串口通信库
import time    # 调用时间库

# 寄存器地址说明，对应微型伺服电缸-BLA系列用户手册8页，2.4寄存器说明
regdict = {
    'deviceType'      : 0x01,   # 设备类型
    'SN'              : 0X02,   # 固件版本
    'ID'              : 0x06,   # ID
    'baudrate'        : 0x07,   # 波特率设置
    'clearErrors'     : 0x08,   # 清除故障命令
    'emergencyStop'   : 0x09,   # 急停命令
    'suspend'         : 0x0A,   # 暂停运动
    'restorePar'      : 0x0B,   # 还原参数命令
    'save'            : 0x0C,   # 保存命令
    'forceAct'        : 0x0E,   # 过温保护设置
    'warmUpSta'       : 0x0F,   # 回温启动设置
    'overCurproSet'   : 0X10,   # 过流保护设置
    'travelLimit'     : 0x13,   # 行程上线
    'controlModel'    : 0x20,   # 控制模式
    'targetValue'     : 0x22,   # 力控目标值（力控模式下有效）
    'targetSpeed'     : 0x23,   # 目标速度（速度模式下有效）
    'targetLocation'  : 0x24,   # 目标位置（速度、定位、伺服模式下有效）
    'softContact'     : 0x25,   # 软接触速度
    'actualLocation'  : 0x26,   # 实际位置
    'current'         : 0x27,   # 电流值，单位mA
    'actualSpeed'     : 0x28,   # 实际速度值
    'actualForce'     : 0x29,   # 实际受力值，单位：g
    'faultCodes'      : 0x2A,   # 故障码
    'actualTem'       : 0x2B,   # 实际温度值
}

# 函数说明：设置串口号和波特率并且打开串口；参数：port为串口号，baudrate为波特率
def openSerial(port, baudrate):
    ser = serial.Serial() # 调用串口通信函数
    ser.port = port
    ser.baudrate = baudrate
    ser.open()            # 打开串口
    return ser

# 函数说明：读电缸状态信息；参数：id为电缸ID号，speed为设置电缸速度， val为设置电缸位置数据
def reedState(ser, id):
    bytes = [0x55, 0xAA]              # 帧头
    bytes.append(0x03)                # 数据长度
    bytes.append(id)                  # ID号
    bytes.append(0x30)                # CMD_RD_STATUS 读寄存器命令标志
    bytes.append(0x00)
    bytes.append(0x00)
    checksum = 0x00                   # 校验和初始化为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]          # 对数据进行加和处理
    checksum &= 0xFF                  # 对校验和取低八位
    bytes.append(checksum)            # 低八位校验和
    ser.write(bytes)                  # 向串口写入数据
    time.sleep(0.01)                  # 延时10ms
    recv = ser.read_all()             # 从端口读字节数据
    if len(recv) == 0:                # 如果返回的数据长度为0，直接返回
        return []
    num = (recv[2] & 0xFF) - 3      # 寄存器数据所返回的数量
    val = []
    for i in range(num):
        val.append(recv[7 + i])
    print('读到的寄存器值依次为：', end='')
    for i in range(num):
        print(val[i], end=' ')
    print()

# 函数说明：写电缸寄存器操作函数；参数：id为电缸ID号，add为控制表索引，num为该帧数据的部分长度，val为所要写入寄存器的数据
def writeRegister(ser, id, add, num, val):
    bytes = [0x55, 0xAA]            # 帧头
    bytes.append(num*2 + 3)         # 帧长度
    bytes.append(id)                # ID号
    bytes.append(0x32)              # CMD_WR 写寄存器命令标志
    bytes.append(add & 0xff)        # 寄存器地址低字节
    bytes.append((add >> 8) & 0xff) # 寄存器地址高字节
    bytes.append(add & 0xff)        # 控制表索引

    for i in range(num):
        bytes.append(val[i])
    checksum = 0x00                 # 校验和初始化为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]        # 对数据进行加和处理
    checksum &= 0xFF                # 对校验和取低八位
    bytes.append(checksum)          # 低八位校验和
    ser.write(bytes)                # 向串口写入数据
    time.sleep(0.01)                # 延时10ms
    ser.read_all()                  # 把返回帧读掉，不处理

# 函数说明：定位运动函数；参数：id为电缸ID号， speed为设置速度数据, val为设置电缸位置数据
# 首先进入位置控制模式，然后设置速度和目标位置
def speed(ser, id, speed, val):
    bytes = [0x55, 0xAA]              # 帧头
    bytes.append(0x05)                # 数据长度
    bytes.append(id)                  # ID号
    bytes.append(0x31)                # CMD_WR_REGISTER 写寄存器命令标志
    bytes.append(0x20)                # 设置工作模式寄存器地址低字节
    bytes.append(0x00)                # 设置工作模式寄存器地址低字节
    bytes.append(0x00)                # 位置模式
    bytes.append(0x00)                # 位置模式
    checksum = 0x00                   # 校验和初始化为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]          # 对数据进行加和处理
    checksum &= 0xFF                  # 对校验和取低八位
    bytes.append(checksum)            # 低八位校验和
    ser.write(bytes)                  # 向串口写入数据
    time.sleep(0.01)                  # 延时10ms

    bytes = [0x55, 0xAA]              # 帧头
    bytes.append(0x07)                # 数据长度
    bytes.append(id)                  # ID号
    bytes.append(0x31)                # CMD_WR_REGISTER 写寄存器命令标志
    bytes.append(0x23)                # 设置速度寄存器地址
    bytes.append(0x00)                # 设置速度寄存器地址
    bytes.append(speed & 0xff)        # 设置速度
    bytes.append((speed >> 8) & 0xff) # 设置速度
    bytes.append(val & 0xff)          # 目标位置
    bytes.append((val >> 8) & 0xff)   # 目标位置
    checksum = 0x00                   # 校验和初始化为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]          # 对数据进行加和处理
    checksum &= 0xFF                  # 对校验和取低八位
    bytes.append(checksum)            # 低八位校验和
    ser.write(bytes)                  # 向串口写入数据
    time.sleep(0.01)                  # 延时10ms
    ser.read_all()                    # 把返回帧读掉，不处理

# 函数说明 伺服模式函数；参数：id为电缸ID号， val为设置电缸目标位置数据
def servo(ser, id, val):
    bytes = [0x55, 0xAA]              # 帧头
    bytes.append(0x05)                # 数据长度
    bytes.append(id)                  # ID号
    bytes.append(0x31)                # CMD_WR_REGISTER 写寄存器命令标志
    bytes.append(0x20)                # 设置工作模式寄存器地址
    bytes.append(0x00)                # 设置工作模式寄存器地址
    bytes.append(0x00)                # 伺服模式
    bytes.append(0x01)                # 伺服模式
    checksum = 0x00                   # 校验和初始化为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]          # 对数据进行加和处理
    checksum &= 0xFF                  # 对校验和取低八位
    bytes.append(checksum)            # 低八位校验和
    ser.write(bytes)                  # 向串口写入数据
    time.sleep(0.01)                  # 延时10ms

    bytes = [0x55, 0xAA]               # 帧头
    bytes.append(0x05)                 # 数据长度
    bytes.append(id)                   # ID号
    bytes.append(0x31)                 # CMD_WR_REGISTER 写寄存器命令标志
    bytes.append(0x24)                 # 设置工作模式寄存器地址
    bytes.append(0x00)                 # 设置工作模式寄存器地址
    bytes.append(val & 0xff)           # 目标位置设置
    bytes.append((val >> 8) & 0xff)    # 目标位置设置
    checksum = 0x00                    # 校验和初始化为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]           # 对数据进行加和处理
    checksum &= 0xFF                   # 对校验和取低八位
    bytes.append(checksum)             # 低八位校验和

    ser.read_all()                    # 把返回帧读掉，不处理

# 函数说明：力控模式函数；参数：id为电缸ID号， force为力控目标值
def force(ser, id, force):
    bytes = [0x55, 0xAA]              # 帧头
    bytes.append(0x05)                # 数据长度
    bytes.append(id)                  # ID号
    bytes.append(0x31)                # CMD_WR_REGISTER 写寄存器命令标志
    bytes.append(0x20)                # 控制模式寄存器地址低字节
    bytes.append(0x00)                # 控制模式寄存器地址高字节
    bytes.append(0x04)                # 设置控制模式为力控模式
    bytes.append(0x00)                # 设置控制模式为力控模式
    checksum = 0x00                   # 校验和初始化为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]          # 对数据进行加和处理
    checksum &= 0xFF                  # 对校验和取低八位
    bytes.append(checksum)            # 低八位校验和
    ser.write(bytes)                  # 向串口写入数据
    time.sleep(0.01)                  # 延时10ms

    bytes = [0x55, 0xAA]              # 帧头
    bytes.append(0x05)                # 数据长度
    bytes.append(id)                  # ID号
    bytes.append(0x31)                # CMD_WR_REGISTER 写寄存器命令标志
    bytes.append(0x22)                # 控制模式寄存器地址低字节
    bytes.append(0x00)                # 控制模式寄存器地址高字节
    bytes.append(force & 0xff)        # 力控目标值
    bytes.append((force >> 8) & 0xff) # 力控目标值
    checksum = 0x00                   # 校验和初始化为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]          # 对数据进行加和处理
    checksum &= 0xFF                  # 对校验和取低八位
    bytes.append(checksum)            # 低八位校验和
    ser.write(bytes)                  # 向串口写入数据

    ser.read_all()                    # 把返回帧读掉，不处理

# 函数说明：快速定位+软接触模式函数；参数：id为电缸ID号， force为力控设置，speed为速度设置，pos为预接触位置设置，val为软接触速度设置
def softcon(ser, id, force, speed, pos, val):
    bytes = [0x55, 0xAA]              # 帧头
    bytes.append(0x05)                # 数据长度
    bytes.append(id)                  # ID号
    bytes.append(0x31)                # CMD_WR_REGISTER 写寄存器命令标志
    bytes.append(0x20)                # 控制模式寄存器地址低字节
    bytes.append(0x00)                # 控制模式寄存器地址高字节
    bytes.append(0x05)                # 设置控制模式为电压模式
    bytes.append(0x00)                # 设置控制模式为电压模式
    checksum = 0x00                   # 校验和初始化为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]          # 对数据进行加和处理
    checksum &= 0xFF                  # 对校验和取低八位
    bytes.append(checksum)            # 低八位校验和
    ser.write(bytes)                  # 向串口写入数据
    time.sleep(0.01)                  # 延时10ms

    bytes = [0x55, 0xAA]              # 帧头
    bytes.append(0x0B)                # 数据长度
    bytes.append(id)                  # ID号
    bytes.append(0x31)                # CMD_WR_REGISTER 写寄存器命令标志
    bytes.append(0x22)                # 设置力控寄存器地址
    bytes.append(0x00)                # 设置力控寄存器地址
    bytes.append(force & 0xff)        # 设置力控设置
    bytes.append((force >> 8) & 0xff) # 设置力控设置
    bytes.append(speed & 0xff)        # 设置速度设置
    bytes.append((speed >> 8) & 0xff) # 设置速度设置
    bytes.append(pos & 0xff)          # 预接触位置设置
    bytes.append((pos >> 8) & 0xff)   # 预接触位置设置
    bytes.append(val & 0xff)          # 软接触速度设置
    bytes.append((val >> 8) & 0xff)   # 软接触速度设置
    checksum = 0x00                   # 校验和初始化为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]          # 对数据进行加和处理
    checksum &= 0xFF                  # 对校验和取低八位
    bytes.append(checksum)            # 低八位校验和
    ser.write(bytes)                  # 向串口写入数据
    ser.read_all()                    # 把返回帧读掉，不处理




# 函数说明：读电缸寄存器操作；参数：id为电缸ID号，add为起始地址，num为该帧数据的部分长度。
def readRegister(ser, id, add, num):
    bytes = [0x55, 0xAA]            # 帧头
    bytes.append(0x04)              # 帧长度
    bytes.append(id)                # id
    bytes.append(0x32)              # CMD_RD 读寄存器命令标志
    bytes.append(add & 0xff)        # 寄存器地址低字节
    bytes.append((add >> 8) & 0xff) # 寄存器地址高字节
    bytes.append(num)
    checksum = 0x00                 # 校验和赋值为0
    for i in range(2, len(bytes)):
        checksum += bytes[i]        # 对数据进行加和处理
    checksum &= 0xFF                # 对校验和取低八位
    bytes.append(checksum)          # 低八位校验和
    ser.write(bytes)                # 向串口写入数据
    time.sleep(0.01)                # 延时10ms
    recv = ser.read_all()           # 从端口读字节数据
    if len(recv) == 0:              # 如果返回的数据长度为0，直接返回
        return []
    num = (recv[2] & 0xFF) - 3      # 寄存器数据所返回的数量
    val = []
    for i in range(num):
        val.append(recv[6 + i])
    if not mute:
        print('读到的寄存器值依次为：', end='')
        for i in range(num):
            print(val[i], end=' ')
        print()
    return val

# 主函数功能：首先打开串口，设置对应的端口和波特率，依次设置电缸运动位置参数
if __name__ == '__main__':
    print('打开串口！')                               # 打印提示字符“打开串口”
    ser = openSerial('COM59', 115200) # 改成自己的串口号和波特率，波特率默认115200
    time.sleep(1)
    print('设置电缸速度以及位置信息')
    speed(ser, 4, 10000,0)            # ID号改为对应电缸的ID号
    time.sleep(1)
    print('设置力控目标值')
    force(ser,1, 10)
    time.sleep(1)
    print('快速定位+软接触模式下，设置力控大小，速度，预接触位置，软接触速度')
    softcon(ser,4, 1000,20000,10000,163)
    time.sleep(1)
    print('读取电缸状态信息')
    reedState(ser, 4)
    # time.sleep(10) # 由于力校准时间较长，请不要漏过这个sleep并尝试重新与手通讯，可能导致插件崩溃
