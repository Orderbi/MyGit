import tkinter as tk
from tkinter import font


class Calculator:
    def __init__(self, root):
        """初始化计算器主窗口"""
        self.root = root
        self.root.title("科学计算器")  # 窗口标题
        self.root.geometry("400x600")  # 窗口尺寸
        self.root.resizable(False, False)  # 禁止调整窗口大小

        # 初始化计算器状态变量
        self.current_input = ""  # 当前输入表达式
        self.total_expression = ""  # 完整计算表达式

        # 设置UI字体
        self.digital_font = font.Font(size=24)  # 数字显示字体
        self.button_font = font.Font(size=18)  # 按钮字体

        # 构建界面
        self._setup_display()  # 创建显示区域
        self._setup_buttons()  # 创建按钮区域

    def _setup_display(self):
        """创建计算器显示区域"""
        # 上部表达式显示框（显示完整计算过程）
        self.total_label = tk.Label(
            self.root,
            text=self.total_expression,
            anchor="e",  # 文本右对齐
            padx=20,  # 水平内边距
            font=self.digital_font,
            fg="gray",  # 文字颜色
            bg="#f0f0f0"  # 背景色f0f0f0
        )
        self.total_label.pack(fill="x", ipady=10)  # 横向填充+垂直内边距

        # 下部输入显示框（显示当前输入）
        self.input_label = tk.Label(
            self.root,
            text=self.current_input,
            anchor="e",
            padx=20,
            font=self.digital_font,
            bg="#f0f0f0" #f0f0f0
        )
        self.input_label.pack(fill="x", ipady=20)

    def _setup_buttons(self):
        """创建计算器按钮布局"""
        button_frame = tk.Frame(self.root)  # 按钮容器框架
        button_frame.pack(expand=True, fill="both")  # 填充剩余空间

        # 按钮定义：文本 + 网格位置(row, column)
        buttons = [
            ("C", 0, 0), ("⌫", 0, 1), ("%", 0, 2), ("/", 0, 3),
            ("7", 1, 0), ("8", 1, 1), ("9", 1, 2), ("*", 1, 3),
            ("4", 2, 0), ("5", 2, 1), ("6", 2, 2), ("-", 2, 3),
            ("1", 3, 0), ("2", 3, 1), ("3", 3, 2), ("+", 3, 3),
            ("±", 4, 0), ("0", 4, 1), (".", 4, 2), ("=", 4, 3)
        ]

        # 动态生成按钮
        for (text, row, col) in buttons:
            btn = tk.Button(
                button_frame,
                text=text,
                font=self.button_font,
                command=lambda t=text: self._on_button_click(t),  # 绑定点击事件
                relief="flat",  # 扁平化按钮样式
                bg="green",  # 默认背景色
                activebackground="#e6e6e6"  # 按下时背景色
            )
            btn.grid(
                row=row, column=col,
                sticky="nsew",  # 按钮填充整个网格
                padx=2, pady=2,  # 网格间距
                ipady=15  # 垂直内边距
            )
            # 配置网格列权重（实现均匀分布）
            button_frame.grid_columnconfigure(col, weight=1)

        # 配置网格行权重
        for row in range(5):
            button_frame.grid_rowconfigure(row, weight=1)

    def _on_button_click(self, value):
        """处理按钮点击事件的核心逻辑"""
        if value == "C":  # 清除所有输入
            self.current_input = ""
            self.total_expression = ""
        elif value == "⌫":  # 删除最后一个字符
            self.current_input = self.current_input[:-1]
        elif value == "=":  # 执行计算
            try:
                self.total_expression += self.current_input
                # 使用eval计算表达式（注意安全风险，实际项目需替换）
                self.current_input = str(eval(self.total_expression))
                self.total_expression = ""
            except Exception:  # 捕获所有计算错误
                self.current_input = "Error"
        elif value == "±":  # 正负切换
            if self.current_input.startswith("-"):
                self.current_input = self.current_input[1:]
            else:
                self.current_input = "-" + self.current_input
        elif value == "%":  # 百分比计算
            try:
                self.current_input = str(float(self.current_input) / 100)
            except ValueError:  # 无效数字处理
                pass
        else:
            if value in "+-*/":  # 运算符处理
                self.total_expression += self.current_input + value
                self.current_input = ""
            else:  # 数字/小数点输入
                self.current_input += value

        self._update_display()  # 更新UI显示

    def _update_display(self):
        """更新显示区域内容"""
        self.input_label.config(text=self.current_input[:12])  # 限制显示长度
        self.total_label.config(text=self.total_expression[:20])


if __name__ == "__main__":
    root = tk.Tk()  # 创建Tkinter根窗口
    calc = Calculator(root)  # 实例化计算器
    root.mainloop()  # 启动主事件循环
