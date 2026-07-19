'''
    HTML格式的邮件内容发送：
        发送一封内容为HTML的邮件。
'''
# 读取邮件统一配置信息
from common.config_util import get_mail_config
from common.smtp_client import send_html_mail
sender, passcode, receivers, rec_str = get_mail_config("Project_a")

# 邮件的正文内容定义
html = '''
    <p>自定义网页版邮件内容发送</p>
    <a href="http://www.baidu.com">点 击 这 里，进 入 百 度</a>
'''
# 发送HTML富文本格式邮件
send_html_mail(sender, passcode, receivers, rec_str, "HTML测试邮件", html)


