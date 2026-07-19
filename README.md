# email_auto_sender 批量邮件自动化工具

## 项目简介
基于Python smtplib 开发的测试场景邮件群发工具，用于批量推送测试通知、测试报告；
支持 ini 统一配置、BCC 全局密送，提供四种邮件发送模式：纯文本、HTML富文本、附件下载邮件、HTML内嵌图片邮件。

## 技术栈
Python3、smtplib、configparser、pathlib、typing、标准email库

## 目录结构
```
email_auto_sender/
├── common/                # 公共工具层
│   ├── read_conf.py       # ini原始配置读取
│   ├── config_util.py     # 邮件配置统一封装（消除脚本重复代码）
│   └── smtp_client.py     # SMTP底层封装：连接、头部、各类邮件发送函数
├── config/                # 配置文件层：仅上传 demo 模板，真实密钥本地自行创建
├── scripts/               # 业务执行脚本：四类邮件独立执行入口
├── assets/                # 静态资源：测试图片、附件文件
├── README.md              # 项目说明文档
└── .gitignore             # Git忽略文件，屏蔽本地私密配置、缓存文件

```
## 运行步骤
1. 将 config/email_conf_demo.ini 填入自己的QQ/163邮箱、收件人邮箱，授权码
2. 进入scripts文件夹，执行对应脚本
```bash
# 发送纯文本邮件
python scripts/email_txt.py
# 发送HTML格式邮件
python scripts/email_html.py
# 发送带图片附件邮件
python scripts/email_attachment.py
# 发送内嵌图片邮件
python scripts/email_img.py

## 项目核心特性
1. 自动识别QQ/163邮箱,自动匹配对应SMTP服务器,无需手动配置host,port
2. 默认BCC全局密送群发,所有收件人互相不可见,保护收件隐私
3. 统一封装配置读取逻辑,所有业务脚本无重复配置代码
4. 自动获取项目绝对路径,解决不同执行目录下图片/附件找不到文件问题
5. 统一捕获各类SMTP异常,给出清晰报错提示,快速定位问题
6. 使用finally统一释放SMTP连接,避免服务连接残留占用