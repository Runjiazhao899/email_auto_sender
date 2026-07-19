from common.config_util import get_mail_config
from common.smtp_client import send_mail_with_attach

# 读取邮件配置信息，一次性获取发件邮箱、授权码、收件列表、密送字符串
sender, passcode, receivers, rec_str = get_mail_config("Project_a")
# 附件文件路径列表
attach_list = ["assets/pic.png", "config/email_conf_demo.ini"]
# 调用底层封装函数发送带附件邮件
send_mail_with_attach(
    sender, passcode, receivers, rec_str, "带附件测试",
    "详见附件文件", attach_list
)