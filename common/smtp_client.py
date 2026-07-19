# -*- coding: utf-8 -*-
"""
SMTP邮件发送底层工具类
功能说明：
1. 自动适配QQ/163邮箱SMTP服务器，统一SSL加密连接、登录校验
2. 全局默认BCC密送群发，保护收件人隐私，杜绝邮箱泄露
3. 封装四类邮件发送能力：纯文本 / HTML富文本 / 带附件 / HTML内嵌图片
4. 统一异常捕获、统一资源释放、自动项目绝对路径适配，解决路径报错问题
5. 高复用、低耦合，所有业务脚本直接调用，无重复冗余代码
"""
import os
import smtplib
from email import encoders
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from typing import List
from email.header import Header
from email.mime.text import MIMEText

# 自动获取项目根目录，统一绝对路径，解决任意位置运行脚本路径找不到文件问题
BASE_DIR = Path(__file__).resolve().parents[1]

def get_smtp_conn(sender: str, passcode: str, timeout: int = 10) -> smtplib.SMTP_SSL:
    """
    根据发件邮箱后缀自动匹配对应SMTP服务器，建立SSL加密连接并完成登录
    :param sender: 发件人邮箱地址（仅支持QQ/163邮箱）
    :param passcode: 邮箱IMAP/POP3授权码（非登录密码）
    :param timeout: 服务器连接超时时间，默认10秒
    :return: 已完成登录认证的SMTP_SSL连接对象
    """
    # 配置主流邮箱SMTP服务器地址、SSL端口映射
    smtp_map = {
        "qq.com": {"host": "smtp.qq.com", "port": 465},
        "163.com": {"host": "smtp.163.com", "port": 465}
    }

    # 截取邮箱后缀，自动匹配服务器
    suffix = sender.split("@")[-1]
    if suffix not in smtp_map:
        raise ValueError(f"暂不支持该邮箱类型：{sender}，仅支持163/QQ邮箱")

    host_info = smtp_map[suffix]
    # 建立SSL安全连接，规避明文传输风险
    conn = smtplib.SMTP_SSL(host_info["host"], host_info["port"], timeout=timeout)
    conn.ehlo()
    # 邮箱授权登录认证
    conn.login(sender, passcode)
    return conn


def build_mail_header(
        msg: MIMEText,
        sender: str,
        rec_str: str,
        email_theme: str,
        from_name: str = "测试推送工具"
) -> MIMEText:
    """
    统一封装邮件头部信息，全局实现BCC密送群发核心逻辑
    核心设计：To字段填自己，真实收件人全部放入Bcc，实现收件人互相不可见
    :param msg: MIME邮件消息对象
    :param sender: 发件人邮箱
    :param rec_str: 逗号拼接的所有收件人邮箱字符串，用于密送填充
    :param email_theme: 邮件主题/标题
    :param from_name: 邮件展示的发件人昵称，支持自定义
    :return: 组装完成的完整邮件对象
    """
    # 组装发件人展示名称 + 邮箱地址，UTF-8编码解决中文乱码
    msg['From'] = Header(from_name, "utf-8").encode() + f" <{sender}>"
    # 密送核心：To字段伪装为自己，所有收件人页面仅看到发件人
    msg['To'] = Header(sender, "utf-8").encode() + f" <{sender}>"
    # Bcc密送字段：存放所有真实收件人，服务器后台单独分发，前端不可见
    msg['Bcc'] = Header(rec_str, "utf-8").encode()
    # 邮件主题编码，兼容中文标题
    msg['Subject'] = Header(email_theme, "utf-8").encode()
    return msg


def send_text_mail(
        sender: str,
        passcode: str,
        receivers: List[str],
        rec_str: str,
        theme: str,
        content: str
) -> None:
    """
    发送纯文本格式密送邮件，适用于简单通知、日志推送
    :param sender: 发件邮箱
    :param passcode: 邮箱授权码
    :param receivers: 收件邮箱列表，供SMTP服务器实际投递
    :param rec_str: 逗号拼接收件人字符串，用于Bcc密送头部
    :param theme: 邮件主题
    :param content: 纯文本邮件正文内容
    """
    conn = None
    try:
        # 获取SMTP加密连接
        conn = get_smtp_conn(sender, passcode)
        # 初始化纯文本邮件对象
        msg = MIMEText(content, "plain", "utf-8")
        # 组装邮件头部密送信息
        msg = build_mail_header(msg, sender, rec_str, theme)
        # 执行邮件批量发送
        conn.sendmail(sender, receivers, msg.as_string())
    except smtplib.SMTPAuthenticationError:
        raise RuntimeError("邮箱登录失败，请检查账号或授权码是否正确")
    except smtplib.SMTPTimeoutError:
        raise RuntimeError("连接邮箱服务器超时，请切换网络（推荐手机热点）重试")
    except smtplib.SMTPRecipientsRefused:
        raise RuntimeError("部分收件邮箱无效，服务器拒绝投递，请检查收件地址")
    except smtplib.SMTPSenderRefused:
        raise RuntimeError("发件邮箱被服务器拦截，可能触发风控，稍后再试")
    except Exception as e:
        raise RuntimeError(f"邮件发送失败：{str(e)}") from e
    finally:
        # 无论成功失败，强制关闭连接，避免连接池占用
        if conn:
            conn.quit()


def send_html_mail(
        sender: str,
        passcode: str,
        receivers: List[str],
        rec_str: str,
        theme: str,
        html_content: str,
        from_name: str = "测试推送工具"
) -> None:
    """
    发送HTML富文本密送邮件，支持颜色、表格、超链接、排版美化
    适用于自动化测试报告、可视化推送场景
    :param sender: 发件邮箱
    :param passcode: 邮箱授权码
    :param receivers: 收件邮箱列表
    :param rec_str: 逗号拼接收件人字符串（密送使用）
    :param theme: 邮件主题
    :param html_content: html格式正文内容
    :param from_name: 自定义发件人昵称
    """
    conn = None
    try:
        conn = get_smtp_conn(sender, passcode)
        # 指定subtype为html，支持富文本渲染
        msg = MIMEText(html_content, "html", "utf-8")
        msg = build_mail_header(msg, sender, rec_str, theme, from_name)
        conn.sendmail(sender, receivers, msg.as_string())
    except smtplib.SMTPAuthenticationError:
        raise RuntimeError("邮箱登录失败，请检查授权码/账号是否正确")
    except smtplib.SMTPTimeoutError:
        raise RuntimeError("连接邮箱服务器超时，请检查网络")
    except smtplib.SMTPRecipientsRefused:
        raise RuntimeError("部分收件邮箱无效，服务器拒绝投递，请检查收件地址")
    except smtplib.SMTPSenderRefused:
        raise RuntimeError("发件邮箱被服务器拦截，可能触发风控，稍后再试")
    except Exception as e:
        raise RuntimeError(f"邮件发送失败：{str(e)}") from e
    finally:
        if conn:
            conn.quit()


def send_mail_with_attach(
        sender: str,
        passcode: str,
        receivers: List[str],
        rec_str: str,
        theme: str,
        content: str,
        attach_path_list: List[str],
        from_name: str = "测试推送工具"
) -> None:
    """
    发送带附件密送邮件，支持多文件批量挂载（日志/截图/表格/报告）
    附件需手动下载查看，适用于正式测试报告归档推送
    :param sender: 发件邮箱
    :param passcode: 邮箱授权码
    :param receivers: 收件邮箱列表
    :param rec_str: 逗号拼接收件人字符串（密送使用）
    :param theme: 邮件主题
    :param content: 邮件正文文本
    :param attach_path_list: 附件相对路径列表，支持多文件
    :param from_name: 自定义发件人昵称
    """
    conn = None
    try:
        conn = get_smtp_conn(sender, passcode)
        # mixed模式：正文 + 附件混合邮件类型
        msg = MIMEMultipart("mixed")
        msg = build_mail_header(msg, sender, rec_str, theme, from_name)

        # 挂载邮件正文
        text_part = MIMEText(content, "plain", "utf-8")
        msg.attach(text_part)

        # 批量遍历并挂载所有附件
        for file_path in attach_path_list:
            filename = os.path.basename(file_path)
            # 拼接项目绝对路径，彻底解决路径报错
            abs_file_path = os.path.join(BASE_DIR, file_path)
            with open(abs_file_path, "rb") as f:
                file_data = f.read()
            # 通用二进制文件流封装
            part = MIMEBase("application", "octet-stream")
            part.set_payload(file_data)
            # base64编码，兼容所有邮箱客户端
            encoders.encode_base64(part)
            # 定义文件为附件下载模式，设置文件名
            part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
            msg.attach(part)

        conn.sendmail(sender, receivers, msg.as_string())
    except FileNotFoundError as e:
        raise RuntimeError(f"附件不存在：{e.filename}")
    except Exception as e:
        raise RuntimeError(f"带附件邮件发送失败：{str(e)}") from e
    finally:
        if conn:
            conn.quit()


def send_html_with_image(
        sender: str,
        passcode: str,
        receivers: List[str],
        rec_str: str,
        theme: str,
        html_content: str,
        img_path: str,
        from_name: str = "测试推送工具"
) -> None:
    """
    发送HTML正文内嵌图片邮件，图片直接渲染展示，无需手动下载
    采用cid关联图片资源，related混合模式，适配所有邮箱预览
    :param sender: 发件邮箱
    :param passcode: 邮箱授权码
    :param receivers: 收件邮箱列表
    :param rec_str: 逗号拼接收件人字符串（密送使用）
    :param theme: 邮件主题
    :param html_content: 带cid引用的html正文
    :param img_path: 图片相对路径
    :param from_name: 自定义发件人昵称
    """
    conn = None
    try:
        conn = get_smtp_conn(sender, passcode)
        # 拼接图片绝对路径，规避运行目录问题
        abs_img_path = os.path.join(BASE_DIR, img_path)
        # related模式：用于正文内嵌资源（图片、视频）
        msg = MIMEMultipart("related")
        msg = build_mail_header(msg, sender, rec_str, theme, from_name)

        # 挂载HTML正文模板
        html_part = MIMEText(html_content, "html", "utf-8")
        msg.attach(html_part)

        # 读取图片二进制流并挂载
        with open(abs_img_path, "rb") as f:
            img_data = f.read()
        img = MIMEImage(img_data)
        # 绑定图片唯一CID标识，HTML通过 cid:img1 引用渲染
        img.add_header("Content-ID", "<img1>")
        msg.attach(img)

        conn.sendmail(sender, receivers, msg.as_string())
    except FileNotFoundError:
        raise RuntimeError(f"内嵌图片不存在：{img_path}")
    except Exception as e:
        raise RuntimeError(f"内嵌图片邮件发送失败：{str(e)}") from e
    finally:
        if conn:
            conn.quit()