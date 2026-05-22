# -*- coding: utf-8 -*-
"""Reader 模块 - 负责CSV文件的编码检测、分隔符检测和安全加载"""

import csv
import os
import chardet
import pandas as pd

# 编码检测置信度阈值，低于此值视为检测失败
ENCODING_CONFIDENCE_THRESHOLD = 0.7


def detect_encoding(file_path):
    """检测文件编码

    使用 chardet 库自动检测文件的编码格式。
    当检测置信度低于阈值时，输出编码检测失败消息。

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
        confidence = result.get('confidence', 0)

        if encoding is None or confidence < ENCODING_CONFIDENCE_THRESHOLD:
            print(f"[Warning] 编码检测失败（置信度: {confidence:.2f}），"
                  f"文件可能使用了不支持的编码或编码已损坏: {file_path}")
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
    对于单列文件，csv.Sniffer 可能抛出 csv.Error，此时安全回退到 ','。

    Args:
        file_path (str): CSV文件路径
        encoding (str): 文件编码，默认为 'utf-8'

    Returns:
        str: 检测到的分隔符，如 ',', '\\t', ';' 等。
             如果检测失败（如单列文件），默认回退到 ','。

    Raises:
        FileNotFoundError: 文件不存在时抛出
    """
    with open(file_path, 'r', encoding=encoding) as f:
        sample = f.read(8192)
        if not sample or not sample.strip():
            return ','
        try:
            dialect = csv.Sniffer().sniff(sample)
            delimiter = dialect.delimiter
            # 单列文件安全处理：如果检测到的分隔符不在实际内容中，回退到 ','
            if delimiter not in sample:
                return ','
            return delimiter
        except csv.Error:
            # csv.Sniffer 对单列文件会抛出 csv.Error，安全回退到 ','
            return ','


def load_csv(file_path):
    """安全加载CSV文件

    自动检测文件编码和分隔符，将CSV文件加载为DataFrame。
    包含完整的异常处理，能够安全处理无效输入文件（包括目录路径）。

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

    # 检测是否为目录路径
    if os.path.isdir(file_path):
        print(f"[Error] 输入路径是目录，不是文件: {file_path}")
        return None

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