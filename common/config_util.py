"""
邮件配置统一读取工具
作用：抽取所有发送脚本重复的ini配置读取逻辑，消除冗余代码，统一管理邮箱配置
"""
from typing import Tuple, List
from common.read_conf import read


def get_mail_config(section: str = "Project_a") -> Tuple[str, str, List[str], str]:
    """
    封装INI配置读取逻辑，一次性获取邮件发送所需全部配置参数，避免业务脚本重复编码
    :param section: ini配置文件分区名，默认使用Project_a分区，支持多套邮箱配置切换
    :return: 元组(sender, passcode, receivers_list, rec_str)
        sender: str - 发件邮箱（QQ/163）
        passcode: str - 邮箱POP3/IMAP授权码，非账号登录密码
        receivers_list: List[str] - 切割后的收件邮箱列表，用于smtp实际投递
        rec_str: str - 原始逗号拼接收件邮箱字符串，用于Bcc密送头部填充
    """
    # 读取指定分区的完整配置字典
    data = read(section)
    # 提取发件邮箱
    sender = data["sender"]
    # 提取邮箱授权码
    passcode = data["pass_code"]
    # 原始未分割的收件人字符串
    rec_str = data["receivers"]
    # 将逗号分隔字符串转为列表，适配sendmail批量投递入参格式
    receivers = rec_str.split(",")
    return sender, passcode, receivers, rec_str