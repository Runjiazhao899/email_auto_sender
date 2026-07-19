from common.config_util import get_mail_config
from common.read_conf import read
from common.smtp_client import send_html_with_image

# 读取ini配置文件，获取全套邮箱参数
sender, passcode, receivers, rec_str = get_mail_config("Project_a")
theme = "内嵌图片测试邮件"

# HTML邮件正文，通过cid绑定本地图片，实现邮件正文直接渲染图片
html_content = """
<h2>自动化测试报告</h2>
<p>下面是截图预览：</p>
<img src="cid:img1" width="700" style="border:1px solid #ccc;">
<p>测试完成时间：2026-07-15</p>
"""

# 图片相对路径，底层工具自动拼接项目绝对路径，规避路径报错
image_path = "assets/pic.png"

# 程序入口：发送正文内嵌图片的HTML富文本邮件
if __name__ == "__main__":
    send_html_with_image(
        sender=sender,
        passcode=passcode,
        receivers=receivers,
        rec_str=rec_str,
        theme=theme,
        html_content=html_content,
        img_path=image_path,
        from_name="自动化测试平台"
    )