"""
INI配置文件读取工具
功能：自动定位项目根目录，读取邮件配置ini文件，返回指定分区的配置字典
解决不同执行目录下配置文件路径找不到的问题，统一项目路径管理
"""
import pathlib
import configparser

def read(project_name: str) -> dict:
    """
    自动定位项目根目录，读取config下的邮件配置文件，返回指定分区所有键值对
    :param project_name: ini配置文件中的分区名称，如 "Project_a"
    :return: dict 该分区下全部配置项 {key: value}
    """
    # 获取当前文件 read_conf.py 的绝对路径
    current_file = pathlib.Path(__file__).resolve()
    # 向上跳转一级目录，得到项目根目录 email_auto_sender/
    root_path = current_file.parents[1]
    # 拼接配置文件完整绝对路径：项目根目录/config/email_conf_demo.ini
    conf_file = root_path / "config" / "email_conf_demo.ini"

    # 初始化配置解析器，指定utf-8编码防止中文乱码
    conf = configparser.ConfigParser()
    conf.read(conf_file, encoding="utf-8")

    # 将指定分区下所有配置转为字典返回，方便上层直接取值
    values = dict(conf.items(project_name))
    return values