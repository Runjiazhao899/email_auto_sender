from common.config_util import get_mail_config
from common.smtp_client import send_text_mail

# 统一读取邮箱配置信息
sender, passcode, receivers, rec_str = get_mail_config("Project_a")

# 发送纯文本格式密送测试邮件
send_text_mail(
    sender=sender,
    passcode=passcode,
    receivers=receivers,
    rec_str=rec_str,
    theme="测试通知",
    content="这是纯文本测试邮件"
)