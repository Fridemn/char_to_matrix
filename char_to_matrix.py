#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字符转16x16矩阵程序
将输入的字符转换为16x16点阵，并生成C语言格式的uint8_t数组
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os


class CharToMatrixConverter:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("字符转16x16矩阵转换器")
        self.root.geometry("800x600")
        
        # 字体相关
        self.font_size = 16
        self.font_path = None
        
        self.setup_ui()
        
    def setup_ui(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 模式选择
        mode_frame = ttk.LabelFrame(main_frame, text="转换模式", padding="10")
        mode_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.mode_var = tk.StringVar(value="text")
        ttk.Radiobutton(mode_frame, text="文字转换", variable=self.mode_var, value="text", 
                       command=self.switch_mode).grid(row=0, column=0, padx=(0, 20))
        ttk.Radiobutton(mode_frame, text="手绘图案", variable=self.mode_var, value="draw", 
                       command=self.switch_mode).grid(row=0, column=1)
        
        # 输入区域
        input_frame = ttk.LabelFrame(main_frame, text="输入设置", padding="10")
        input_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 字符输入
        self.text_input_frame = ttk.Frame(input_frame)
        self.text_input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        ttk.Label(self.text_input_frame, text="输入字符:").grid(row=0, column=0, sticky=tk.W)
        self.char_entry = ttk.Entry(self.text_input_frame, width=20)
        self.char_entry.grid(row=0, column=1, padx=(10, 0))
        self.char_entry.insert(0, "三")
        
        # 手绘设置框架
        self.draw_input_frame = ttk.Frame(input_frame)
        
        ttk.Label(self.draw_input_frame, text="画笔大小:").grid(row=0, column=0, sticky=tk.W)
        self.brush_size_var = tk.IntVar(value=1)
        brush_frame = ttk.Frame(self.draw_input_frame)
        brush_frame.grid(row=0, column=1, padx=(10, 0))
        ttk.Radiobutton(brush_frame, text="1像素", variable=self.brush_size_var, value=1).grid(row=0, column=0)
        ttk.Radiobutton(brush_frame, text="2像素", variable=self.brush_size_var, value=2).grid(row=0, column=1, padx=(10, 0))
        
        ttk.Label(self.draw_input_frame, text="绘制模式:").grid(row=1, column=0, sticky=tk.W, pady=(10, 0))
        self.draw_mode_var = tk.StringVar(value="draw")
        draw_mode_frame = ttk.Frame(self.draw_input_frame)
        draw_mode_frame.grid(row=1, column=1, padx=(10, 0), pady=(10, 0))
        ttk.Radiobutton(draw_mode_frame, text="绘制", variable=self.draw_mode_var, value="draw").grid(row=0, column=0)
        ttk.Radiobutton(draw_mode_frame, text="擦除", variable=self.draw_mode_var, value="erase").grid(row=0, column=1, padx=(10, 0))
        
        clear_button = ttk.Button(self.draw_input_frame, text="清空画布", command=self.clear_canvas)
        clear_button.grid(row=2, column=0, columnspan=2, pady=(10, 0))
        
        # 变量名输入
        ttk.Label(input_frame, text="变量名:").grid(row=2, column=0, sticky=tk.W, pady=(10, 0))
        self.var_name_entry = ttk.Entry(input_frame, width=20)
        self.var_name_entry.grid(row=2, column=1, padx=(10, 0), pady=(10, 0))
        self.var_name_entry.insert(0, "char_matrix")
        
        # 字体选择（仅文字模式）
        self.font_frame = ttk.Frame(input_frame)
        self.font_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        ttk.Label(self.font_frame, text="字体文件:").grid(row=0, column=0, sticky=tk.W)
        font_select_frame = ttk.Frame(self.font_frame)
        font_select_frame.grid(row=0, column=1, padx=(10, 0), sticky=(tk.W, tk.E))
        
        self.font_path_var = tk.StringVar(value="使用系统默认字体")
        ttk.Label(font_select_frame, textvariable=self.font_path_var, width=30).grid(row=0, column=0)
        ttk.Button(font_select_frame, text="选择字体", command=self.select_font).grid(row=0, column=1, padx=(10, 0))
        
        # 控制按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="生成矩阵", command=self.generate_matrix).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(button_frame, text="保存到文件", command=self.save_to_file).grid(row=0, column=1, padx=(0, 10))
        ttk.Button(button_frame, text="清空", command=self.clear_output).grid(row=0, column=2)
        
        # 左侧：预览区域
        preview_frame = ttk.LabelFrame(main_frame, text="字符预览", padding="10")
        preview_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        # Canvas用于显示字符预览（也用于手绘）
        self.preview_canvas = tk.Canvas(preview_frame, width=200, height=200, bg="white")
        self.preview_canvas.grid(row=0, column=0)
        
        # 初始化手绘画布数据
        self.canvas_matrix = np.zeros((16, 16), dtype=np.uint8)
        self.is_drawing = False
        
        # 绑定鼠标事件（用于手绘模式）
        self.preview_canvas.bind("<Button-1>", self.start_draw)
        self.preview_canvas.bind("<B1-Motion>", self.draw_pixel)
        self.preview_canvas.bind("<ButtonRelease-1>", self.stop_draw)
        
        # 右侧：输出区域
        output_frame = ttk.LabelFrame(main_frame, text="C语言数组输出", padding="10")
        output_frame.grid(row=3, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        
        # 输出文本框
        self.output_text = tk.Text(output_frame, width=50, height=20, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(output_frame, orient="vertical", command=self.output_text.yview)
        self.output_text.configure(yscrollcommand=scrollbar.set)
        
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        
        # 初始化界面模式
        self.switch_mode()
        
    def select_font(self):
        """选择字体文件"""
        filetypes = [
            ("TrueType字体", "*.ttf"),
            ("OpenType字体", "*.otf"),
            ("所有文件", "*.*")
        ]
        
        font_path = filedialog.askopenfilename(
            title="选择字体文件",
            filetypes=filetypes
        )
        
        if font_path:
            self.font_path = font_path
            font_name = os.path.basename(font_path)
            self.font_path_var.set(f"已选择: {font_name}")
        
    def char_to_16x16_matrix(self, char):
        """将字符转换为16x16点阵"""
        # 创建16x16的图像
        img = Image.new('L', (16, 16), 255)  # 白色背景
        draw = ImageDraw.Draw(img)
        
        try:
            if self.font_path and os.path.exists(self.font_path):
                # 使用指定的字体文件
                font = ImageFont.truetype(self.font_path, self.font_size)
            else:
                # 尝试使用系统默认字体
                try:
                    # Windows系统中文字体
                    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", self.font_size)
                except:
                    try:
                        # 尝试其他常见中文字体
                        font = ImageFont.truetype("C:/Windows/Fonts/simsun.ttc", self.font_size)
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
        
        return binary_matrix, img
    
    def matrix_to_c_array(self, matrix, var_name):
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
    
    def generate_matrix(self):
        """生成矩阵"""
        var_name = self.var_name_entry.get().strip()
        
        if not var_name:
            messagebox.showerror("错误", "请输入变量名")
            return
        
        try:
            mode = self.mode_var.get()
            
            if mode == "text":
                # 文字模式
                char = self.char_entry.get().strip()
                if not char:
                    messagebox.showerror("错误", "请输入要转换的字符")
                    return
                
                # 转换字符为矩阵
                matrix, img = self.char_to_16x16_matrix(char[0])  # 只取第一个字符
                
                # 更新预览
                self.update_preview(img)
            else:
                # 手绘模式
                matrix = self.canvas_matrix.copy()
                
                # 创建预览图像
                img = Image.fromarray((255 - matrix * 255).astype(np.uint8), 'L')
            
            # 生成C代码
            c_code = self.matrix_to_c_array(matrix, var_name)
            
            # 显示结果
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(1.0, c_code)
            
        except Exception as e:
            messagebox.showerror("错误", f"生成矩阵时出错: {str(e)}")
    
    def update_preview(self, img):
        """更新字符预览"""
        # 将16x16图像放大到192x192以便观察
        preview_img = img.resize((192, 192), Image.NEAREST)
        
        # 清空画布
        self.preview_canvas.delete("all")
        
        # 转换为numpy数组以便处理
        preview_array = np.array(preview_img)
        
        # 在画布上绘制像素
        pixel_size = 192 // 16  # 每个像素的显示大小
        for row in range(16):
            for col in range(16):
                x1 = col * pixel_size + 4
                y1 = row * pixel_size + 4
                x2 = x1 + pixel_size
                y2 = y1 + pixel_size
                
                # 根据像素值选择颜色
                if preview_array[row * pixel_size, col * pixel_size] < 128:
                    color = "black"
                else:
                    color = "white"
                
                self.preview_canvas.create_rectangle(x1, y1, x2, y2, 
                                                   fill=color, outline="gray")
    
    def save_to_file(self):
        """保存到文件"""
        content = self.output_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("警告", "没有可保存的内容")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存C数组文件",
            defaultextension=".h",
            filetypes=[
                ("C头文件", "*.h"),
                ("C源文件", "*.c"),
                ("文本文件", "*.txt"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("成功", f"文件已保存到: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"保存文件时出错: {str(e)}")
    
    def clear_output(self):
        """清空输出"""
        self.output_text.delete(1.0, tk.END)
        if self.mode_var.get() == "draw":
            self.init_draw_canvas()
        else:
            self.preview_canvas.delete("all")
    
    def switch_mode(self):
        """切换文字/手绘模式"""
        mode = self.mode_var.get()
        if mode == "text":
            # 显示文字输入控件
            self.text_input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E))
            self.font_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
            # 隐藏手绘控件
            self.draw_input_frame.grid_remove()
            # 更新预览框标题
            preview_frame = self.preview_canvas.master
            preview_frame.config(text="字符预览")
        else:
            # 显示手绘控件
            self.draw_input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E))
            # 隐藏文字输入控件
            self.text_input_frame.grid_remove()
            self.font_frame.grid_remove()
            # 更新预览框标题
            preview_frame = self.preview_canvas.master
            preview_frame.config(text="手绘画布 (16x16)")
            # 初始化手绘画布
            self.init_draw_canvas()
    
    def init_draw_canvas(self):
        """初始化手绘画布"""
        self.canvas_matrix = np.zeros((16, 16), dtype=np.uint8)
        self.draw_canvas_grid()
    
    def draw_canvas_grid(self):
        """绘制画布网格"""
        self.preview_canvas.delete("all")
        pixel_size = 192 // 16  # 每个像素的显示大小
        
        # 绘制网格
        for row in range(16):
            for col in range(16):
                x1 = col * pixel_size + 4
                y1 = row * pixel_size + 4
                x2 = x1 + pixel_size
                y2 = y1 + pixel_size
                
                # 根据矩阵值选择颜色
                if self.canvas_matrix[row][col]:
                    color = "black"
                else:
                    color = "white"
                
                # 创建矩形，添加标签以便后续修改
                rect_id = self.preview_canvas.create_rectangle(
                    x1, y1, x2, y2, 
                    fill=color, outline="gray", tags=f"pixel_{row}_{col}"
                )
    
    def clear_canvas(self):
        """清空画布"""
        if self.mode_var.get() == "draw":
            self.init_draw_canvas()
    
    def canvas_to_matrix_coords(self, x, y):
        """将画布坐标转换为矩阵坐标"""
        pixel_size = 192 // 16
        col = (x - 4) // pixel_size
        row = (y - 4) // pixel_size
        return row, col
    
    def start_draw(self, event):
        """开始绘制"""
        if self.mode_var.get() == "draw":
            self.is_drawing = True
            self.draw_pixel(event)
    
    def draw_pixel(self, event):
        """绘制像素"""
        if not self.is_drawing or self.mode_var.get() != "draw":
            return
        
        row, col = self.canvas_to_matrix_coords(event.x, event.y)
        if 0 <= row < 16 and 0 <= col < 16:
            brush_size = self.brush_size_var.get()
            draw_mode = self.draw_mode_var.get()
            
            # 设置像素值
            value = 1 if draw_mode == "draw" else 0
            
            # 应用画笔大小
            for dr in range(-brush_size//2, brush_size//2 + 1):
                for dc in range(-brush_size//2, brush_size//2 + 1):
                    new_row, new_col = row + dr, col + dc
                    if 0 <= new_row < 16 and 0 <= new_col < 16:
                        self.canvas_matrix[new_row][new_col] = value
            
            # 更新画布显示
            self.update_draw_canvas()
    
    def stop_draw(self, event):
        """停止绘制"""
        self.is_drawing = False
    
    def update_draw_canvas(self):
        """更新手绘画布显示"""
        pixel_size = 192 // 16
        
        for row in range(16):
            for col in range(16):
                # 根据矩阵值选择颜色
                if self.canvas_matrix[row][col]:
                    color = "black"
                else:
                    color = "white"
                
                # 更新对应的矩形颜色
                self.preview_canvas.itemconfig(f"pixel_{row}_{col}", fill=color)
    

    def run(self):
        """运行程序"""
        self.root.mainloop()


def main():
    """主函数"""
    print("启动字符转16x16矩阵转换器...")
    app = CharToMatrixConverter()
    app.run()


if __name__ == "__main__":
    main()
