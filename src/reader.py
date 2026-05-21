# -*- coding: utf-8 -*-
"""Reader 模块 - 负责CSV文件的编码检测、分隔符检测和安全加载"""

import chardet


def detect_encoding(file_path):
    """检测文件编码

    使用 chardet 库自动检测文件的编码格式。

    Args:
        file_path (str): CSV文件路径

    Returns:
        str: 检测到的编码名称，如 'utf-8', 'gbk' 等。
             如果检测失败，默认回退到 'utf-8'。

    Raises:
        FileNotFoundError: 文件不存在时抛出
    """
    with open(file_path, 'rb') as f:
        raw_data = f.read()
        result = chardet.detect(raw_data)
        encoding = result.get('encoding', 'utf-8')
        if encoding is None:
            encoding = 'utf-8'

    # 标准化编码名称：GB18030 是 GBK 的超集，统一映射为 GBK
    if encoding.upper() in ('GB18030', 'GB2312'):
        encoding = 'gbk'

    # 统一大小写
    encoding = encoding.lower()

    return encoding
