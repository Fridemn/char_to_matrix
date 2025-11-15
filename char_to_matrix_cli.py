#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
命令行版本：字符转16x16矩阵程序
简单的命令行工具，将字符转换为C语言格式的uint8_t数组
"""

import sys
import argparse
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os


def char_to_16x16_matrix(char, font_path=None, font_size=16):
    """将字符转换为16x16点阵"""
    # 创建16x16的图像
    img = Image.new('L', (16, 16), 255)  # 白色背景
    draw = ImageDraw.Draw(img)
    
    try:
        if font_path and os.path.exists(font_path):
            # 使用指定的字体文件
            font = ImageFont.truetype(font_path, font_size)
        else:
            # 尝试使用系统默认字体
            try:
                # Windows系统中文字体
                font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", font_size)
            except:
                try:
                    # 尝试其他常见中文字体
                    font = ImageFont.truetype("C:/Windows/Fonts/simsun.ttc", font_size)
                except:
                    # 使用PIL默认字体
                    font = ImageFont.load_default()
    except Exception as e:
        print(f"字体加载失败: {e}")
        font = ImageFont.load_default()
    
    # 获取字符的边界框
    bbox = draw.textbbox((0, 0), char, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # 计算居中位置
    x = (16 - text_width) // 2
    y = (16 - text_height) // 2 - bbox[1]  # 调整y位置以补偿基线偏移
    
    # 绘制字符
    draw.text((x, y), char, font=font, fill=0)  # 黑色字符
    
    # 转换为numpy数组
    matrix = np.array(img)
    
    # 转换为二值矩阵（0或1）
    binary_matrix = (matrix < 128).astype(np.uint8)
    
    return binary_matrix


def matrix_to_c_array(matrix, var_name):
    """将16x16矩阵转换为C语言uint8_t数组格式"""
    # 将16x16矩阵转换为128字节的数组
    # 每个字节表示8个像素点
    bytes_array = []
    
    for row in range(16):
        for col_byte in range(2):  # 每行2个字节（16位）
            byte_val = 0
            for bit in range(8):
                col = col_byte * 8 + bit
                if col < 16 and matrix[row][col]:
                    byte_val |= (1 << bit)
            bytes_array.append(byte_val)
    
    # 生成C语言格式的数组
    c_code = f"const uint8_t {var_name}[] U8X8_PROGMEM = \n{{\n"
    
    for i, byte_val in enumerate(bytes_array):
        if i % 8 == 0:
            c_code += "    "
        c_code += f"0x{byte_val:02X}"
        if i < len(bytes_array) - 1:
            c_code += ","
        if (i + 1) % 8 == 0:
            c_code += "\n"
        else:
            c_code += " "
    
    if len(bytes_array) % 8 != 0:
        c_code += "\n"
    c_code += "};"
    
    return c_code


def print_matrix_visual(matrix):
    """以可视化方式打印矩阵"""
    print("\n16x16点阵预览:")
    print("+" + "-" * 32 + "+")
    for row in range(16):
        print("|", end="")
        for col in range(16):
            if matrix[row][col]:
                print("██", end="")  # 实心方块表示1
            else:
                print("  ", end="")  # 空格表示0
        print("|")
    print("+" + "-" * 32 + "+")


def main():
    parser = argparse.ArgumentParser(description='将字符转换为16x16矩阵的C语言数组')
    parser.add_argument('char', help='要转换的字符')
    parser.add_argument('-n', '--name', default='char_matrix', help='变量名 (默认: char_matrix)')
    parser.add_argument('-f', '--font', help='字体文件路径')
    parser.add_argument('-s', '--size', type=int, default=16, help='字体大小 (默认: 16)')
    parser.add_argument('-o', '--output', help='输出文件路径')
    parser.add_argument('-v', '--visual', action='store_true', help='显示点阵预览')
    
    args = parser.parse_args()
    
    try:
        # 转换字符为矩阵
        char = args.char[0]  # 只取第一个字符
        matrix = char_to_16x16_matrix(char, args.font, args.size)
        
        # 生成C代码
        c_code = matrix_to_c_array(matrix, args.name)
        
        # 显示可视化预览
        if args.visual:
            print_matrix_visual(matrix)
        
        # 输出结果
        if args.output:
            # 保存到文件
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(c_code)
            print(f"\nC数组代码已保存到: {args.output}")
        else:
            # 打印到控制台
            print(f"\n生成的C数组代码:")
            print("=" * 50)
            print(c_code)
            print("=" * 50)
        
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
