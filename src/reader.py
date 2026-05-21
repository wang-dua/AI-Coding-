# -*- coding: utf-8 -*-
"""Reader 模块 - 负责CSV文件的编码检测、分隔符检测和安全加载"""

import csv
import chardet
import pandas as pd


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


def detect_delimiter(file_path, encoding='utf-8'):
    """检测CSV文件的分隔符

    使用 csv.Sniffer 自动检测文件中使用的分隔符。

    Args:
        file_path (str): CSV文件路径
        encoding (str): 文件编码，默认为 'utf-8'

    Returns:
        str: 检测到的分隔符，如 ',', '\\t', ';' 等。
             如果检测失败，默认回退到 ','。

    Raises:
        FileNotFoundError: 文件不存在时抛出
    """
    with open(file_path, 'r', encoding=encoding) as f:
        sample = f.read(8192)
        try:
            dialect = csv.Sniffer().sniff(sample)
            return dialect.delimiter
        except csv.Error:
            return ','


def load_csv(file_path):
    """安全加载CSV文件

    自动检测文件编码和分隔符，将CSV文件加载为DataFrame。
    包含完整的异常处理，能够安全处理无效输入文件。

    Args:
        file_path (str): CSV文件路径

    Returns:
        pandas.DataFrame: 加载的DataFrame。
            如果发生异常，返回 None。

    Raises:
        ValueError: 文件路径为空时抛出
    """
    if not isinstance(file_path, str) or not file_path.strip():
        raise ValueError("文件路径不能为空")

    try:
        encoding = detect_encoding(file_path)
        delimiter = detect_delimiter(file_path, encoding)
        df = pd.read_csv(file_path, encoding=encoding, delimiter=delimiter)
        return df
    except FileNotFoundError:
        print(f"[Error] 文件不存在: {file_path}")
        return None
    except pd.errors.EmptyDataError:
        print(f"[Error] 文件为空，无法加载: {file_path}")
        return None
    except Exception as e:
        print(f"[Error] 加载文件时发生错误: {file_path}, {type(e).__name__}: {e}")
        return None

def func():
    print("import ok")